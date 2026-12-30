---
docType: review
layer: project
reviewType: slice
slice: watch-and-review-open-prs
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/388-slice.watch-and-review-open-prs.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: dfee12d433afac27efb3688b6aa1f0115d24789e
reviewedBlob: 97275ea49edabb20448a01ba095b0054f1ff0fc0
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 97
injected:
  - key: input
    path: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md"
    chars: 31034
    sha256: ab86dc1f4123431b0f84b15180ab17febc5da83f789975c4e1f7de6144302445
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
    chars: 31533
    sha256: b4bea4bceac0dc4fca46aa1288282023237e510aa373703a049b56a92aedea55
    whole: true
filesRead:
  - "src/squadron/codehost/protocol.py"
  - "src/squadron/codehost/worktree.py"
  - "src/squadron/codehost/github_cli.py"
  - "src/squadron/codehost/models.py"
  - "src/squadron/pipeline/background_review.py"
  - "src/squadron/cli/background/start.py"
  - "src/squadron/pipeline/start_failure_kind.py"
  - "src/squadron/cli/commands/review_start_checks.py"
  - "src/squadron/cli/commands/review_background.py"
  - "src/squadron/cli/background/start_hook.py"
  - "src/squadron/cli/background/launcher.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_progress.py"
  - "src/squadron/cli/commands/review_pr_start.py"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "src/squadron/review/pr_comment.py"
  - "tests/codehost/test_import_boundaries.py"
  - "tests/review/test_pr_markers_doc.py"
  - "tests/docs/test_background_doc.py"
  - "src/squadron/pipeline/review_job.py"
  - "src/squadron/cli/commands/run_background.py"
  - "src/squadron/data/recipes/claude-code-review.yaml"
  - "src/squadron/providers/codex/reviewer_limits.py"
  - "src/squadron/providers/codex/agent.py"
  - "src/squadron/review/reviews_dir.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/cli/commands/review_pr_inline.py"
  - "src/squadron/review/default_reviewer.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/data/recipes/sonnet-high-behavior.yaml"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "src/squadron/core/models.py"
  - "src/squadron/cli/background/credentials.py"
  - "src/squadron/providers/auth.py"
searches:
  - "list_files src/squadron/{codehost,pr,pipeline,cli/background,review}/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/cli/commands/{review,run_background,pr}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep lock_exclusive_nowait|claude-code-review|external_reviews_dir|pr_watch|Squadron review \u2014 no blocking|reviewed_sha|OpenPullRequest|list_open_pull_requests in /Users/manta/source/repos/manta/squadron/src"
  - "grep first|PAGE|LIMIT|submodule|class |def list_|def find_marked|def serves_host|def resolve_locator|RepositoryLocator in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep is_cross_repository|isCrossRepository|headRepository|isCrossRepo|cross_repo in /Users/manta/source/repos/manta/squadron/src"
  - "grep NOTHING_TO_REVIEW|REVIEW_RUNNING|TARGET_NOT_FOUND|nothing_to_review|review_running in /Users/manta/source/repos/manta/squadron/src"
  - "grep empty_scope_kind|EmptyScopeError|def review_pr|def start_review|run_background|BackgroundStart\\(|start_worker\\(|REVIEW_RUNNING|ReviewRunningError in /Users/manta/source/repos/manta/squadron/src"
  - "grep \\.ready\\(|ready_blocking|\\.started\\(|\\.describe\\(|current_start_hook|def review_pr|current_review_job in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep code_host_kind|def render_code_host_error|def resolve_for_review|def fetch_pull_request|def assemble_pr_metadata|def _resolve_live_head|def post_review|def _post_inline|def build_inline_plan|def compose_summary|def check_judge_options|def run_judge|def apply_judgement in /Users/manta/source/repos/manta/squadron/src"
  - "grep verdict=|reviewed_marker|def parse_reviewed_marker|REVIEWED_MARKER|squadron-reviewed|def review_body|compose_summary\\(|compose_comment\\(|_resolve_live_head\\(|post_review\\(|build_inline_plan\\(|_post_inline\\( in /Users/manta/source/repos/manta/squadron"
  - "grep verdict=|parse_reviewed_marker|REVIEWED_MARKER|def review_body|compose_summary\\(|compose_comment\\(|_resolve_live_head\\(|post_review\\(|build_inline_plan\\(|_post_inline\\(|post_saved_review\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep compose_summary|compose_comment|_resolve_live_head|post_review\\(|build_inline_plan|_post_inline|post_saved_review|parse_reviewed_marker|BackgroundStart|ScratchWorktree\\(|run_judge\\(|SubprocessRunner|start_review\\(|_start\\(|ready_blocking|mark_started|check_judge_options in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ScratchWorktree\\(|run_judge\\(|BackgroundStart\\(|start_review\\(|compose_comment\\(|\\.new\\(_unused|_unused_id|resolve_reviews_dir\\(|is_cross_repository in /Users/manta/source/repos/manta/squadron/src"
  - "grep compose_summary|compose_comment|ScratchWorktree\\(|run_judge\\(|BackgroundStart\\(|_resolve_live_head|build_inline_plan|post_review\\(|resolve_reviews_dir|marker_for in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/**/{test_import_boundaries,test_pr_markers_doc,test_*doc*,test_*size*,test_*line*,test_cli_help*,test_commands*}.py in /Users/manta/source/repos/manta/squadron"
  - "grep orphaned|not_found|unreadable|unknown_status|timed_out|class ReviewFailureKind|class ReviewJob|def wait|NOT_FOUND|ORPHANED|UNREADABLE|UNKNOWN_STATUS|TIMED_OUT in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def |class |WAIT|wait in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_wait.py"
  - "grep sandbox|recipe_can_run|def code_review_model|claude-code|command_reviewer|is_command|read-only|workspace-write in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"sandbox\"|sandbox:|\\bsandbox\\b.*profile|recipe_can_run|def code_review_model|claude-code-review|command reviewer|claude_code_command in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep sandbox in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep Squadron review \u2014 PASS|Squadron review \u2014  in /Users/manta/source/repos/manta/squadron/tests"
  - "grep author_login|login=|OperatorIdentity\\(|identify_operator|verdict\\b.*parametrize|parametrize.*verdict|\\\"PASS\\\"|PASS in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep author|operator|OPERATOR|login in /Users/manta/source/repos/manta/squadron/tests/cli/pr_post_support.py"
  - "grep author|operator|OPERATOR|login in /Users/manta/source/repos/manta/squadron/tests/cli/pr_judge_support.py"
  - "grep mikemikimike|OPERATOR_LOGIN|operator_login=|OperatorIdentity\\(login|login=\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^from|^import|def posted_summary|def _summary|summary =|summary= in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_sorted_post.py"
  - "grep ScratchWorktree|BackgroundStart|start_worker|sys\\.argv|submodule in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ScratchWorktree|BackgroundStart|start_worker|sys\\.argv|submodule in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep reviewer_options|\\\"command\\\"|\\.command\\b|command: in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "list_files {src/squadron/data/recipes/sonnet-high-behavior.yaml,docs/COMMANDS.md,docs/PR-MARKERS.md,docs/AGENT-OVERVIEW.md,docs/examples/**,commands/sq/pr.md,commands/agents/sq-pr/SKILL.md,pyproject.toml,.github/workflows/*.yml} in /Users/manta/source/repos/manta/squadron"
  - "grep ^name\\s*=|^\\[project.scripts\\]|^sq\\s*=|squadron-ai in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep Exit\\(code=2\\)|code=2\\b|exit code 2|EXIT_.* = 2|FAIL.*exit|verdict.*exit in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep Exit\\(code=|_exit_on\\(|exit_code_for|verdict_exit in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep pr_app|review_pr|import .*commands|add_typer|pr_watch in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep Exit|sys\\.exit|raise typer in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_judge.py"
  - "grep 231 of 248|231 of the 248|231/248|248 bugs|231 of in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep judge_failure\\(|raise .*Exit|typer\\.Exit in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_judge.py"
  - "grep 231|248 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md"
  - "grep def find_marked_comments|def list_marked_threads|Thirteen|__protocol_attrs__|dir\\(CodeHost\\)|CodeHost\\)|getmembers|_TIMEOUT_SECONDS\\s*= in /Users/manta/source/repos/manta/squadron"
  - "grep repository_scoped|qualif in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep repository_scoped in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep mark_started\\(|review_start\\( in /Users/manta/source/repos/manta/squadron"
  - "grep diff_exclude_patterns in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep diff_exclude_patterns|\\.md|docs/ in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/code.yaml"
  - "grep ConfigKey|CONFIG_KEYS|KEYS\\b|keys\\.py in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_|docs|COMMANDS|README|assert in /Users/manta/source/repos/manta/squadron/tests/config/test_keys.py"
  - "grep def _worktree_root|worktrees\"|squadron.*worktrees|\"worktrees\" in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/worktree.py"
  - "grep def wait|\\\"wait\\\"|RecordKind\\.REVIEW|BackgroundReviewStore|wait_for_run in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep glob\\(|\\*-review|pr-\\*|pr-\\{|pr-\\d|\\bpr- in /Users/manta/source/repos/manta/squadron/src/squadron/pr/inputs.py"
  - "grep signal\\.|SIGTERM|SIGINT|KeyboardInterrupt in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep JUDGE_FAILED|POST_FAILED|PROVIDER_ERROR|NOT_SAVED|NO_VERDICT|note_failed\\(|def refuse|def printed_failure in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep 391|388|daily|example workflow in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep reads_only_cwd in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep bash in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep allowed_tools:|allowed_tools\\s*=|allowed_tools\\] in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/code.yaml"
  - "grep def check_profile|def _check_claude|claude.*login|logged in|credentials_file|\\.credentials|CLAUDE_CODE_OAUTH|ANTHROPIC_API_KEY in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def is_valid|class .*Strategy|class .*Auth|return True|return False|keychain|\\.credentials|setup_hint in /Users/manta/source/repos/manta/squadron/src/squadron/providers/auth.py"
  - "grep def resolve_locator|def resolve_pull_request_target|def resolve_repo_cwd|def check_judge_options|def fetch_pull_request\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 98
promptTokens: 12916388
cachedTokens: 12608633
cacheWriteTokens: 307631
completionTokens: 206941
durationSeconds: 859.7
costUsd: 1.319268
costBasis: provider
runId: run-20261227-p4-822e54db
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: concern
    category: error-handling
    summary: "A signal during a start does not exit 0 as D9 says"
    location: "src/squadron/cli/background/start.py:126-140"
  - id: F002
    severity: concern
    category: state-sequencing
    summary: "The attempt is written after the review is already live"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:140"
  - id: F003
    severity: concern
    category: error-handling
    summary: "A failed state write is not handled"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:150-151"
  - id: F004
    severity: concern
    category: error-handling
    summary: "A corrupt state file can only be cleared by hand"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:249-250"
  - id: F005
    severity: concern
    category: error-handling
    summary: "An unexpected start failure ends the watcher, against D1"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:271"
  - id: F006
    severity: concern
    category: error-handling
    summary: "An unauthenticated or missing `gh` makes the watcher loop instead of exit"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:270-271"
  - id: F007
    severity: concern
    category: testing
    summary: "The normal FAIL-verdict path has no Test Case"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:520-552"
  - id: F008
    severity: concern
    category: error-handling
    summary: "D8 treats exit 2 as success, which also covers usage errors"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:350"
  - id: F009
    severity: concern
    category: testing
    summary: "The D6 test table misses PASS assertions and a wrapper"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:569-576"
  - id: F010
    severity: concern
    category: testing
    summary: "D7's new required argument breaks two test stand-ins"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:569-576"
  - id: F011
    severity: concern
    category: architecture
    summary: "Watched reviews are saved outside the project's reviews directory"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:187-190"
    conflictsWith: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - id: F012
    severity: concern
    category: consistency
    summary: "The watcher's output never says where a review was saved"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:414-426"
  - id: F013
    severity: concern
    category: architecture
    summary: "`--dry-run` does not show what would be posted"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:403"
  - id: F014
    severity: concern
    category: process
    summary: "The live check cannot pass before a release this work does not make"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:346"
  - id: F015
    severity: concern
    category: scope
    summary: "The design is heavier than it needs to be in three places"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:209"
  - id: F016
    severity: note
    category: risk
    summary: "The risk section omits the plan's second named risk"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:554-563"
  - id: F017
    severity: note
    category: consistency
    summary: "`--reviews-dir` changes the saved file's name"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:187-190"
  - id: F018
    severity: note
    category: consistency
    summary: "The Overview's \"no squadron review yet\" is not the rule D3 applies"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:42"
  - id: F019
    severity: note
    category: contract
    summary: "The exit code for a pass that leaves a pull request for the next pass is unstated"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:404-406"
  - id: F020
    severity: note
    category: state
    summary: "The scope of \"in a row\" for `provider_error` is unstated"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:241-243"
  - id: F021
    severity: note
    category: contract
    summary: "Kinds for watcher-level failures are not named"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:275-276"
  - id: F022
    severity: note
    category: state
    summary: "A timed-out wait records `failed` while the worker still runs"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:256-263"
  - id: F023
    severity: note
    category: docs
    summary: "Two credential models are in the slice"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:96-97"
  - id: F024
    severity: note
    category: testing
    summary: "Invalid values and option combinations have no Test Case lines"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:288"
  - id: F025
    severity: note
    category: nfr
    summary: "The new listing's time bound is not restated"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:209-212"
  - id: F026
    severity: note
    category: structure
    summary: "`review_pr.py` is 642 lines, and the design adds to it"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:582"
  - id: F027
    severity: note
    category: docs
    summary: "The protocol docstring's operation count is already stale"
    location: "src/squadron/codehost/protocol.py:1-3"
  - id: F028
    severity: pass
    category: integration
    summary: "The D4 start, wait and failure kinds exist in the code"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:256-271"
  - id: F029
    severity: pass
    category: security
    summary: "D10's sandbox rule matches the reviewer's read limit"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:382-385"
  - id: F030
    severity: pass
    category: integration
    summary: "D4's claim that squadron cannot check a Claude login holds"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:241-243"
  - id: F031
    severity: pass
    category: integration
    summary: "The fork flag D7 needs is reachable on both paths"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:327"
---

# Review: slice — slice 388

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A signal during a start does not exit 0 as D9 says

description: D9 (`project-documents/user/slices/388-slice.watch-and-review-open-prs.md:369-371`) says SIGINT and SIGTERM exit at once with 0, and that a signal during a start "stops that start, as 482 does today." 482 does not do that. `BackgroundStart._attempt` catches the `StartInterruptedError` raised on KeyboardInterrupt (`launcher.py:117-119`) and returns a failed Attempt ("Interrupted. Nothing was started.", START_FAILED). It does not re-raise. D4's start table (`:269-271`) sends any start failure outside its named kinds to exit 1, so Ctrl-C during a start exits 1 under the design's own table. SIGTERM has no handler in `cli/background`; the only SIGTERM use is the launcher's own `killpg` (`launcher.py:175`), so the default action ends the watcher without `_stop()`. Fix: name the handler the watcher installs. A handler that raises SystemExit(0) passes through `_Start.wait`'s `except BaseException` and exits 0. Then state the exit code for an interrupted start in D9.

### [CONCERN] The attempt is written after the review is already live

description: Data Flow says "start a background review → record the attempt → wait". A receipt means the worker has already created its record and sent `started` (`review_progress.py:114-137`), so the review is running before the watcher writes anything. A kill or signal in that gap leaves a live review with no attempt. The next watcher has nothing to settle (D4, `:246-247`, covers only a recorded `running`). The outcome is never recorded, the run is not counted for D5, and the state file does not know the head. The run id is known before the start (`review_background.py:182`, `_unused_id`). Fix: write `running` with that id before calling the start. Replace it with the outcome on a receipt or a failed start.

### [CONCERN] A failed state write is not handled

description: The design covers a killed write (`:151`) but not a write that raises, such as a full disk or a read-only directory. The 484 writer logs a WARNING and continues (`background_review.py:267-272`). If the watcher does the same, the next pass does not see the attempt, starts the same head again, and the D5 count is short by one. D5 is the only guard on spend. Fix: a failed write ends the pass with exit 1 before any further start, and the message names the path and the kind.

### [CONCERN] A corrupt state file can only be cleared by hand

description: An unreadable state file stops the watcher with its path (`:249-250`; test `:544`). The design names no way to continue except editing or deleting the file. A state that only a person editing files can end is a sequencing gap. Fix: name a command or flag, for example `sq pr watch --reset-state`, that moves the file aside, logs a WARNING with its path, and starts the counts at zero. Add a Test Case line for it.

### [CONCERN] An unexpected start failure ends the watcher, against D1

description: D1 says "a crash ends one review and not the watcher" (`:166`). A worker that dies before `ready` gives START_FAILED ("The worker ended with exit code N and wrote nothing", `start.py:182-196`). The "any other" row at `:271` sends that to exit 1. A transient crash before the start therefore stops an unattended watcher, while the same crash after the start ends only that review. Fix: list `start_failed` explicitly, with its outcome (pass ends and the loop goes on, or exit 1 after a stated number of consecutive occurrences).

### [CONCERN] An unauthenticated or missing `gh` makes the watcher loop instead of exit

description: `:270` says a CodeHostError in the watcher's own calls ends the pass and the loop goes on. HostUnauthenticatedError and GitHubCliMissingError are CodeHostErrors (`codehost/errors.py:39-43`). At the start they map to `missing_credential` and `gh_missing` (`review_start_checks.py:51-52`), and `:271` says waiting does not fix a missing credential. So a watcher whose `gh` is logged out writes a WARNING every 300 s and never exits. The identify-operator call at start (`:134`) has no failure row at all. Fix: exit 1 for HostUnauthenticatedError, GitHubCliMissingError and OperatorUnidentifiedError (`errors.py:227`), and add a row for the identify call.

### [CONCERN] The normal FAIL-verdict path has no Test Case

description: A FAIL verdict is the usual result for a pull request with a bug, and the walkthrough's three pull requests each have one. The design decides the outcome: exit 0 under `--once` (`:404-406`), `posted FAIL <url>` (`:419`), and the summary read after each review (`:428-430`). The worker exits 2 on FAIL (`review.py:533-553`), and the record is `completed` only because `reached_end` is set. None of this has a Test Case line. Fix: add one line for a FAIL review posted (outcome `posted`, exit 0, verdict on the line), and one for a failed summary read (`posted` alone).

### [CONCERN] D8 treats exit 2 as success, which also covers usage errors

description: Exit 2 is FAIL (`review.py:533-553`, `_exit_on`), so the rule is right for a posted review. Click and Typer also exit 2 on a usage error, such as a bad flag. A broken `sq` command line then turns the check green with no review posted, and the row's meaning ("a review was posted") is false. Fix: pass the step on exit 0, or on exit 2 only when the output carries the posted summary URL. Make the workflow test (`:363-364`) check the same condition.

### [CONCERN] The D6 test table misses PASS assertions and a wrapper

description: D6 makes `compose_summary` take a new required argument. The table lists the tests that change, but misses two places. (1) `tests/cli/test_review_pr_sorted_post.py:132` and `:157` assert `## Squadron review — {verdict}` with a PASS case, on the `pr_post_support` fixture whose PR author is `mikemikimike` (`pr_post_support.py:86`). Under D6 that heading changes and the test fails. (2) `compose_comment` (`src/squadron/review/pr_comment.py:49-53`) calls `compose_summary`, and the design names only `compose_summary`'s signature change. Fix: add (1) to the table, and say whether `compose_comment` takes the argument or is removed.

### [CONCERN] D7's new required argument breaks two test stand-ins

description: D7 makes a new argument required on `ScratchWorktree` and `run_judge`. Two test stand-ins are built on the current signatures and are not in the table. `tests/cli/pr_judge_support.py:222-224` is the `FakeScratchWorktree` factory, which "stands in for ScratchWorktree's constructor". `tests/cli/conftest.py:322` monkeypatches `review_pr_judge.ScratchWorktree` with a harness. Fix: list both in the table, with the change each needs.

### [CONCERN] Watched reviews are saved outside the project's reviews directory

description: The architecture says a PR review saves "into the project's reviews directory when one exists" (arch `:189-191`). D2 has the watcher always pass `--reviews-dir` with the external directory, so in a repository that has `project-documents/user/reviews` the watched reviews go elsewhere. The stated reason, to keep untracked files out of the working tree, is sound. But the design departs from the architecture for this invocation and does not say so. Fix: either record the departure as an amendment to the architecture's persistence rule, or keep the project folder when it exists and accept the untracked files. Bringing D2 back in line changes what the watcher writes into the operator's checkout.

### [CONCERN] The watcher's output never says where a review was saved

description: The architecture requires that "the chosen location and its source are printed with the result" (arch `:270-271`). The UI lines show the posted URL and verdict, not the saved path or the rule that chose it (`ReviewsDirRule`, `review/reviews_dir.py:37-43`). With `--reviews-dir` always passed, the rule is always FLAG, so the operator cannot find the file from the output. Fix: add the saved path and rule to the `posted` line, or name the log line that carries them.

### [CONCERN] `--dry-run` does not show what would be posted

description: The architecture requires that each posting operation "has a dry-run form that prints what would be sent" (arch `:129-131`). The watcher's `--dry-run` (`:403`) prints a decision per pull request, not the comment. A preview of the comment needs a model call. The design should say where the preview is: `sq review pr <url> --from FILE --post --dry-run` shows the comment for a saved review without a new model call. Or it should state the departure.

### [CONCERN] The live check cannot pass before a release this work does not make

description: The example workflow installs the released package (`uv tool install squadron-ai`, `:346`). The success criterion requires the workflow to run as written on a real repository (`:459-460`). The released package will not contain this slice until the minor release that Special Considerations names (`:583`). A release is not something this work can perform. Fix: name the release as the precondition of that criterion, or have the live check install the checked-out commit (`uv tool install` from the repository). Keep the released install for after the release.

### [CONCERN] The design is heavier than it needs to be in three places

description: Most of the weight comes from the plan's own scope: the filters, `--retry-failed`, the outside limit, D6, D7, D9 and D10. Do not cut those. The plan at 388 names them (`380-slices.pull-request-workflow.md:284-286`). Three parts can go without changing that contract. (1) `OpenPullRequest.title` (`:209`) is used by no rule and no UI line. (2) The D4 prose for an unreadable state file, a second watcher and `--dry-run` (`:249-253`) repeats Test Cases `:543-544` and `:532`. Keep one line each in Test Cases and cut the prose. (3) The rationale for rejected options (`:254`, `:293-294`) belongs in the decision log, not in the slice.

### [NOTE] The risk section omits the plan's second named risk

description: The plan names two risks for 388: unattended model spend, and host rate limits when polling (`380-slices.pull-request-workflow.md:318`). The Risk Assessment covers one technical risk and handles spend through D5. It says nothing about rate limits, which surface as a CodeHostError that ends the pass (`:270`). Add the rate-limit risk and its handling.

### [NOTE] `--reviews-dir` changes the saved file's name

description: A FLAG rule is not repository-scoped, so the review's name gains the owner-repo qualifier (`review_pr.py:516` with `review/reviews_dir.py:46-60`). A hand review of the same pull request in the same default directory has no qualifier. `pr/inputs.py:152` still matches both names, so nothing breaks. Name the difference in D2.

### [NOTE] The Overview's "no squadron review yet" is not the rule D3 applies

description: The Overview says the watcher reviews a head that "has no squadron review yet". D3 counts only the operator's reviewed marker (`:195-196`), and Test Case `:538` says a summary posted without `--inline` does not count, so a hand `--post` gets a second review. The Overview should state the rule D3 uses.

### [NOTE] The exit code for a pass that leaves a pull request for the next pass is unstated

description: `--once` exits 0 when every due pull request "was reviewed or held by a limit" and 1 when a review failed. A pull request left for the next pass after `review_running` or `target_not_found` (`:269`) is neither. Name the exit code for that case.

### [NOTE] The scope of "in a row" for `provider_error` is unstated

description: It is not stated whether the count of consecutive `provider_error` ends lives in memory or in the state file. If it is in memory, a restart resets it. Say which.

### [NOTE] Kinds for watcher-level failures are not named

description: D4 says every failure, "a refused second watcher and an unreadable state file included", is logged with its kind. Neither has a kind in the design. Name them, or say what the kind field holds for them.

### [NOTE] A timed-out wait records `failed` while the worker still runs

description: After three hours the wait ends with `timed_out` and the attempt becomes `failed`, but the worker is still alive and may post. The head then stays `failed`, and the state file reports a failure that later becomes a posted review. Say whether `timed_out` keeps the attempt `running`.

### [NOTE] Two credential models are in the slice

description: The Prerequisites name a Claude subscription for the live run (`:96-97`). D8 gives the CI review step an `ANTHROPIC_API_KEY` (`:348`). They bill differently, and D5 is about money. Say which credential the watcher uses and which the workflow uses.

### [NOTE] Invalid values and option combinations have no Test Case lines

description: `--max-per-day 0` (the first limit must be at least 1), a negative `--max-outside-per-day`, and `--dry-run` with `--retry-failed` (`:252-253`) are refused by the design but have no Test Case lines (`:520-552`). Add one line each.

### [NOTE] The new listing's time bound is not restated

description: The architecture requires every host call to be bounded by a timeout constant (arch `:146-147`). The adapter's bound is `HOST_COMMAND_TIMEOUT_SECONDS = 30` (`codehost/github_cli.py:86`), per call. A pass makes one listing plus one marker lookup per new head. State the bound per call and the worst-case pass length.

### [NOTE] `review_pr.py` is 642 lines, and the design adds to it

description: The project guideline is about 300 lines per source file. D6 and D7 add arguments to `review_pr.py`, `review_pr_from.py` and `review_pr_judge.py`. Special Considerations notes the size and says the file only passes values on, but names no split. Name the split, or say why the size is accepted.

### [NOTE] The protocol docstring's operation count is already stale

description: The docstring says "Thirteen operations, exactly as the design's listing gives them". The protocol already has more than thirteen methods, and this design adds one. Update the count or drop it when the method is added.

### [PASS] The D4 start, wait and failure kinds exist in the code

description: Verified. `StartFailureKind` has `review_running`, `target_not_found`, `host_failed`, `start_timeout`, `start_unconfirmed`, `missing_credential` and `classification_failed` (`pipeline/start_failure_kind.py:11-43`). The five wait outcomes D4 names exist (`pipeline/run_wait.py:42-46`). `ReviewFailureKind` has `provider_error`, `judge_failed` and `post_failed` (`pipeline/review_job.py:30-37`). Judge and post failures are recorded through `failing_as` (`review_pr.py:569`, `:622`, `:630`). The `nothing_to_review` check runs after `mark_started`, so it is a record failure and not a start failure (`review_pr.py:430-441`).

### [PASS] D10's sandbox rule matches the reviewer's read limit

description: Verified. The Codex read limit applies only to a read-only sandbox (`providers/codex/agent.py:275-284`). Reviews set `reads_only_cwd=True` (`review/review_client.py:346`, `review/command_review/config.py:60`). A profile that sets `sandbox` to anything else therefore lets the reviewer read beyond the checkout, as D10 says. The default reviewer, `sonnet-high-behavior`, has no command (`data/recipes/sonnet-high-behavior.yaml`), so the default run is not refused.

### [PASS] D4's claim that squadron cannot check a Claude login holds

description: Verified. `check_profile` (`cli/background/credentials.py:12-30`) calls `is_valid()`, and the SDK profile's session strategy returns True (`providers/auth.py:221-222`). A missing Claude login therefore reaches the reviewer and ends as `provider_error`, as D4 says.

### [PASS] The fork flag D7 needs is reachable on both paths

description: Verified. `ResolvedPullRequest.is_cross_repository` exists (`codehost/models.py:93`). `ScratchWorktree.__enter__` runs the submodule step unconditionally (`codehost/worktree.py:328-329`, `:336-358`). The `--from` path gets a `ResolvedPullRequest` from `resolve_and_fetch_pull_request` (`review_pr_from.py:102`), so the flag is available there as well as in `review_pr.py`.

### Run Digest

- Response length: 39914 chars
- Response is newline-free: no
- Tool calls made: 97
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 98
- Tokens — prompt / cached / cache write / completion / reasoning: 12916388 / 12608633 / 307631 / 206941 / not computed
- Duration: 859.7 s
- Cost: $1.32 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 31
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 31
- Finding-shaped matches — surviving validation: 31

## Resolution

- Finding 1 (signal during a start): changed. D9 names one handler for both signals that raises `SystemExit(0)`; the launcher stops the worker and passes it on. Test line added.
- Finding 2 (attempt written after the review is live): changed. The attempt is written as `starting`, with the review id, before the start; the next watcher settles it by that id (Data Flow, D1, D4). Test line added.
- Finding 3 (failed state write): changed. It ends the watcher with exit 1 and the path, and no review starts without a written attempt (D4). Test line added.
- Finding 4 (corrupt state file): changed. The message has the `mv` command that sets the file aside and says what that does (D4). A `--reset-state` flag was rejected: writes replace the file whole, so this should be rare, and one command does it.
- Finding 5 (unexpected start failure): changed. `start_failed` ends the pass and the loop goes on (D4). Test line added.
- Finding 6 (`gh` missing or signed out): changed. The watcher's own errors get their kind from `code_host_kind` and follow the same table, so both exit 1; any such error before the first pass exits 1 (D4). Test line added.
- Finding 7 (FAIL verdict has no Test Case): changed. Test lines added for a posted FAIL and for a summary that cannot be read.
- Finding 8 (exit 2 counted as success): changed. The rule is cut. The command's exit code is the check: red when a finding blocks or there is no whole review (D8).
- Finding 9 (D6 test table): changed. `test_review_pr_sorted_post.py` is in the table, and D6 says that `compose_comment` takes the argument.
- Finding 10 (D7 stand-ins): changed. `JudgeHarness.worktree` in `pr_judge_support.py` is in the table. `conftest.py` only installs it and needs no change of its own.
- Finding 11 (reviews saved outside the project): changed. The departure stays; the architecture's persistence rule now names it, and D2 says so.
- Finding 12 (output does not say where a review was saved): changed. The directory and its rule are printed once at the beginning, and the file with each posted review (D2, UI Specifications).
- Finding 13 (`--dry-run` shows no comment): changed. API Contracts names the command that prints the comment, since that takes a review.
- Finding 14 (live check needs a release): rejected. The workflow uses nothing this slice adds, so the released package can run it. D8 now says that 0.26.7 and later have every option the command uses.
- Finding 15 (three heavy places): changed in part. Cut `title`, the prose on a second watcher and `--dry-run`, and the rationale on 484's records. The dollar limit keeps one sentence, because the plan asks for a bound on money and a reader will look for it.
- Finding 16 (rate-limit risk): deferred, note. An idle pass is one call for every 100 open pull requests (D3), and a refusal by the host ends the pass (D4).
- Finding 17 (`--reviews-dir` changes the file name): deferred, note. The reviewer found that nothing breaks, and the path is now printed.
- Finding 18 (Overview states another rule than D3): changed. The Overview names the operator's reviewed marker.
- Finding 19 (exit code for a pull request left for the next pass): deferred, note. For the task breakdown.
- Finding 20 (scope of "in a row"): deferred, note. For the task breakdown.
- Finding 21 (kinds of watcher-level failures): deferred, note. For the task breakdown.
- Finding 22 (timed-out wait is `failed`): deferred, note. Keeping it `running` would make the next watcher wait three hours again.
- Finding 23 (two credential models): rejected, note. The Prerequisites give the subscription for the live run and D8 the key for the workflow.
- Finding 24 (invalid values have no Test Case): deferred, note. The refusal of `--dry-run` with `--retry-failed` got a line with finding 15.
- Finding 25 (time bound of the listing): deferred, note. The listing goes through the adapter's one `gh` call, which has the bound.
- Finding 26 (`review_pr.py` size): deferred, note. This slice only passes values on there.
- Finding 27 (stale count in the protocol docstring): deferred, note. The line is edited when the operation is added.
- Findings 28 to 31 (pass): no change needed.
