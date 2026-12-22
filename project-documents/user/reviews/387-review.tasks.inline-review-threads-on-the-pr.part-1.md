---
docType: review
layer: project
reviewType: tasks
slice: inline-review-threads-on-the-pr
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261222
dateUpdated: 20261222
reviewedSha: fd4395840de5646aceb3db37068d4c87d9fc7b2e
reviewedBlob: baeef4815c943e2106dfac50091ecdbe3b5d4d57
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md"
    chars: 24014
    sha256: bca43acae1c22e1a862d4ce75827d8f8c6548597125bcbc3192dbca7dd3b488f
    whole: true
  - key: against
    path: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md"
    chars: 41123
    sha256: 702a117bdb1f3f26d21a8ba16cf72b70993a1a5d46f29b830b6a817113a4e964
    whole: true
filesRead:
  - "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/review/pr_comment.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/codehost/github_cli.py"
  - "src/squadron/codehost/github_queries.py"
  - "src/squadron/codehost/errors.py"
  - "src/squadron/codehost/github_parse.py"
  - "src/squadron/codehost/models.py"
  - "src/squadron/codehost/head_resolution.py"
  - "src/squadron/codehost/refs.py"
  - "tests/cli/test_review_pr.py"
  - "tests/codehost/fake_runner.py"
  - "tests/cli/test_command_surface.py"
  - "tests/review/rounds/test_changed_lines.py"
  - "tests/codehost/fixtures/gh/README.md"
  - "tests/codehost/test_import_boundaries.py"
  - "src/squadron/codehost/protocol.py"
  - "tests/codehost/test_github_cli.py"
  - "tests/cli/test_pr_show.py"
  - "tests/cli/conftest.py"
  - "src/squadron/cli/commands/review.py"
searches:
  - "grep def compute_changed_lines|def parse_hunk_headers|def paths_match|def location_span|def location_path|def verdict_from_findings|CHANGED_LINES_MARGIN\\s*=|MARKER_PREFIX\\s*=|_MAX_RENDERED_FINDINGS|65536|_neutralize_marker|MAX_DISCUSSION_PAGES\\s*=|def _run_gh|def _log_and_raise|def _classify_http_status|\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep def compute_changed_lines|def parse_hunk_headers|def paths_match|def location_span|def location_path|def verdict_from_findings|CHANGED_LINES_MARGIN\\s*=|MARKER_PREFIX\\s*=|_MAX_RENDERED_FINDINGS|65536|_neutralize_marker|MAX_DISCUSSION_PAGES\\s*=|def _run_gh|def _log_and_raise|def _classify_http_status|\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep compute_changed_lines|parse_hunk_headers|_neutralize_marker|_post_review|_resolve_live_head|_UNUSED_REMOTE_NAME|class FakeProcessRunner|def write_calls|_run_review_command|assemble_pr_metadata|structural|def find_marked_comments|def list_unresolved_discussions in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def to_discussions|class ReviewDiscussion|class PullRequestRecord|class FetchedRange|class ResolvedPullRequest|head_sha|def _graphql|422|def open_pull_request|class HostComment|def resolve_pull_request|def reviewed_sha|def key in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "list_files src/squadron/codehost/**/head_resolution.py in /Users/manta/source/repos/manta/squadron"
  - "grep def resolve_head|def fetch_and_range|return .*head|head_sha=|expected in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep commands\\.review_pr|commands import review_pr|from squadron\\.cli\\.commands\\.review_pr in /Users/manta/source/repos/manta/squadron"
  - "grep pyright|reportUnnecessary|include|exclude|\\[tool\\.pyright\\]|strict in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep __subclasses__|operation count|Twenty|twenty|len\\(.*CodeHost|dir\\(CodeHost|get_type_hints|inspect\\.getmembers|runtime_checkable|list_unresolved_discussions in /Users/manta/source/repos/manta/squadron"
  - "grep codehost\\.errors|codehost import errors|__subclasses__|getmembers in /Users/manta/source/repos/manta/squadron/tests"
  - "grep errors_module|all twenty|CodeHostError\\)|__dict__|vars\\(|dir\\(errors in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep def frontmatter_fields|def reviewed_sha|def filename_stem in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/commands/sq/review.md in /Users/manta/source/repos/manta/squadron"
  - "grep compute_changed_lines|apply_gating_scope in /Users/manta/source/repos/manta/squadron/src"
  - "grep squadron\\.cli\\.commands\\.review_pr|getLogger\\(|logger= in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "list_files {tests/review/test_pr_comment.py,tests/review/test_models.py,tests/cli/test_review_save.py,tests/cli/test_review_pr_persistence.py,tests/review/rounds/test_gating_scope.py,tests/review/rounds/git_repo.py,tests/codehost/test_github_reviews.py,src/squadron/cli/commands/review_pr_post.py,src/squadron/r\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep def pr_review_repo|src/a\\.py|src/other\\.py|class (ReviewThread|PostedReview|ThreadDraft|SummaryOnlyReason|PostableReview|ExistingThread|ThreadPlan|SavedPrReview|ReviewPostRejectedError|ReviewThreadsTruncatedError)\\b|def _require_object in /Users/manta/source/repos/manta/squadron"
  - "list_files .venv/bin/pyright* in /Users/manta/source/repos/manta/squadron"
  - "grep pyright in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep def compute_changed_lines|def parse_hunk_headers|CHANGED_LINES_MARGIN\\s*=|class ChangedLines|def location_span|def location_path|def verdict_from_findings|def paths_match|def compose_comment|def _neutralize_marker|_neutralize_marker\\(|MARKER_PREFIX\\s*=|_MAX_RENDERED_FINDINGS|def _run_gh|def _log_and\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep _post_review|_resolve_live_head|_UNUSED_REMOTE_NAME|review_pr\\. in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def find_marked_comments|def identify_operator in /Users/manta/source/repos/manta/squadron"
  - "grep class \\w*(Fake|Host|Runner)\\w*|def patched_host|def write_calls|def list_unresolved_discussions|def post_comment|stdin in /Users/manta/source/repos/manta/squadron/tests"
  - "grep class FakeProcessRunner|def write_calls|def run\\(|def calls|stdin|def _take|prefix in /Users/manta/source/repos/manta/squadron"
  - "grep 422|errors in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_cli.py"
  - "grep reviewThreads|REVIEW_THREADS_QUERY|isOutdated|head_sha=|class FetchedRange|head_sha: in /Users/manta/source/repos/manta/squadron/src /Users/manta/source/repos/manta/squadron/tests"
  - "grep reviewThreads|REVIEW_THREADS_QUERY|isOutdated|class FetchedRange|head_sha in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^    def \\w+\\(|^class FetchedRange|head_sha:|class ReviewDiscussion|body: str in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep head_sha|record.head_sha|head_resolution in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/pr.py"
  - "grep head_sha|def |api_head|pr_ref in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/head_resolution.py"
  - "grep _neutralize_marker|neutralize_marker|compose_comment|MARKER_PREFIX|marker_for in /Users/manta/source/repos/manta/squadron"
  - "grep DELETION_PATH|^def test_|^from|^import|def _git|def _repo in /Users/manta/source/repos/manta/squadron/tests/review/rounds/test_changed_lines.py"
  - "grep class Severity|class StructuredFinding|location_verified|class ReviewFinding|class ReviewResult|def to_dict|structured_findings|description:|def verdict_from_findings|def _exit_on|def verdict_from_severities in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\||^#|pr_review|tests/codehost/fixtures/gh in /Users/manta/source/repos/manta/squadron/tests/codehost/fixtures/gh/README.md"
  - "grep compute_changed_lines|MAX_DISCUSSION_PAGES|Subcommand: pr|## Subcommand in /Users/manta/source/repos/manta/squadron"
  - "grep CodeHost\\b|list_unresolved_discussions in /Users/manta/source/repos/manta/squadron/tests"
  - "grep --post|--dry-run in /Users/manta/source/repos/manta/squadron/commands"
  - "grep \\[tool\\.pyright\\]|include|exclude|typeCheckingMode|strict in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep as_json|target|reviewed_sha|frontmatter_fields in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep SKILL|agents/sq-review|sq-review in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files {src/squadron/review/pr_threads.py,src/squadron/review/saved_pr_review.py,src/squadron/codehost/github_reviews.py,src/squadron/cli/commands/review_pr_post.py,src/squadron/cli/commands/review_pr_inline.py,src/squadron/cli/commands/review_pr_from.py,docs/PR-MARKERS.md,docs/COMMANDS.md,tests/review/rou\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep def find_marked_comments|startswith|marker in|if marker in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_cli.py"
  - "grep \"errors\"|\"status\"|\"message\"|\"resource\" in /Users/manta/source/repos/manta/squadron/tests/codehost/fixtures/gh/rest-422.json"
  - "grep caplog|logger=|commands\\.review_pr[\"']|commands\\.review_pr\\. in /Users/manta/source/repos/manta/squadron/tests/cli"
turns: 104
promptTokens: 6587195
cachedTokens: 6125195
cacheWriteTokens: 461910
completionTokens: 312585
durationSeconds: 1228.6
costUsd: 1.26209
runId: run-20261222-p5-893080b4
squadronVersion: 0.25.18
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Commit markers after all twelve tasks, one on a commit with no test"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:102"
  - id: F002
    severity: concern
    category: error-handling
    summary: "Budget edge cases for the unthreaded block are not specified"
    location: "src/squadron/review/pr_comment.py:18-21"
  - id: F003
    severity: concern
    category: coverage
    summary: "The design's \"visible list is whole\" test case has no test"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:246-247"
  - id: F004
    severity: concern
    category: completability
    summary: "Task 9 names no PR to capture from, and its README step does not fit the table"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:305-306"
  - id: F005
    severity: concern
    category: proportionality
    summary: "`pr_threads.py` will likely pass ~300 lines, and the plan names no split"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:123"
  - id: F006
    severity: concern
    category: coverage
    summary: "Post-push and partial-match criteria have no test; 20.1 says Task 13 covers the push case"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:231"
  - id: F007
    severity: concern
    category: coverage
    summary: "The review-payload criterion is tested only for its basic case"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:61-63"
  - id: F008
    severity: concern
    category: scope
    summary: "Task 15.1 widens the JSON change from PR reviews to every targeted save"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:107-109"
  - id: F009
    severity: concern
    category: verification
    summary: "Task 1.2 verification cannot pass as written"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:100"
  - id: F010
    severity: concern
    category: existing-code
    summary: "The `ChangedLines` docstring states the meaning the added-only mode reverses"
    location: "src/squadron/review/rounds/changed_lines.py:45-46"
  - id: F011
    severity: concern
    category: coverage
    summary: "No reader for the reviewed marker, though 388 must tell a reviewed head from it"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:136"
  - id: F012
    severity: concern
    category: completability
    summary: "Task 11 names no parse of the success response and tests none"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:346"
  - id: F013
    severity: concern
    category: error-handling
    summary: "Saved-review errors have no named handler, so a bad file becomes a traceback"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:126-128"
  - id: F014
    severity: concern
    category: correctness
    summary: "Severity direction is stated backwards, so placement can silently match nothing"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:162-163"
  - id: F015
    severity: concern
    category: contract
    summary: "Summary-only finding id uses the cited path, which contradicts D15"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:203-204"
  - id: F016
    severity: concern
    category: architecture
    summary: "Thread body imports `pr_comment`, which pulls the host's models into `pr_threads`"
    location: "src/squadron/review/pr_comment.py:12"
  - id: F017
    severity: concern
    category: testing
    summary: "The \"next to a deletion-only hunk\" test cannot fail"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:172-175"
  - id: F018
    severity: concern
    category: safety
    summary: "Pending-review cleanup deletes every pending review on the scratch PR"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:374-376"
  - id: F019
    severity: concern
    category: contract
    summary: "`errors[]` entries are objects, but the error type takes strings"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:284-286"
  - id: F020
    severity: concern
    category: docs
    summary: "The agent copy of the `pr` section is not updated"
    location: "commands/agents/sq-review/SKILL.md:284"
  - id: F021
    severity: concern
    category: contract
    summary: "`--from` exits 0 on a FAIL verdict, which the LLD does not decide (Part 2)"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:162-163"
  - id: F022
    severity: note
    category: contract
    summary: "`plan_threads` does not check for a marker; the CLI is protected only by the adapter"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:205-206"
  - id: F023
    severity: note
    category: contract
    summary: "A summary-only id uses the cited path; D15 uses the diff path when one matches"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:202-204"
  - id: F024
    severity: note
    category: boundaries
    summary: "`pr_threads.py` would depend on `codehost.models` through `neutralize_marker`"
    location: "src/squadron/review/pr_comment.py:12"
  - id: F025
    severity: note
    category: existing-tests
    summary: "The pinned error-class count and constructor need more than the count change"
    location: "tests/cli/test_pr_show.py:348"
  - id: F026
    severity: note
    category: verification
    summary: "Tasks 10.1 and 11.1 cite pyright for a fake-host edit that pyright does not check"
    location: "tests/cli/test_review_pr.py:106-113"
  - id: F027
    severity: note
    category: typing
    summary: "The Protocol in Task 5.2 may not satisfy strict pyright with a frozen dataclass (unverified)"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:196-197"
  - id: F028
    severity: note
    category: sequencing
    summary: "The summary, with the reviewed marker, is written before the thread write"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:50-53"
  - id: F029
    severity: note
    category: completability
    summary: "The conversion of `errors[]` entries to strings is not stated"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:284-285"
  - id: F030
    severity: note
    category: rules
    summary: "The unthreaded marker prefix is a literal, not a named constant"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:232"
  - id: F031
    severity: note
    category: testing
    summary: "`git diff --stat` does not list the new untracked file"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:99-100"
  - id: F032
    severity: note
    category: docs
    summary: "A test comment names `_post_review`, which Task 1 renames"
    location: "tests/cli/test_review_pr_post.py:37"
  - id: F033
    severity: note
    category: contract
    summary: "`ChangedLines` docstring is now wrong for `added_only` output"
    location: "src/squadron/review/rounds/changed_lines.py:43-47"
  - id: F034
    severity: note
    category: commits
    summary: "Task 8's commit message mixes a refactor with new feature code"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:298"
  - id: F035
    severity: note
    category: docs
    summary: "The protocol's operation count is already off, and Task 11 does not update it"
    location: "src/squadron/codehost/protocol.py:3"
  - id: F036
    severity: note
    category: testing
    summary: "The fake-host edits are not needed for type checking"
    location: "tests/cli/test_review_pr.py:106"
  - id: F037
    severity: note
    category: correctness
    summary: "`list_marked_threads` must not reuse `to_discussions`"
    location: "src/squadron/codehost/github_parse.py:132"
  - id: F038
    severity: note
    category: typing
    summary: "Protocol attributes may not match the frozen dataclass (unverified)"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:196-197"
  - id: F039
    severity: note
    category: error-handling
    summary: "Thread bodies have no length cap"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:189-193"
  - id: F040
    severity: note
    category: sequencing
    summary: "The reviewed marker is written before the threads (Part 2)"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:47-53"
  - id: F041
    severity: note
    category: correctness
    summary: "\"Nearest the span\" is not defined"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:167"
  - id: F042
    severity: note
    category: docs
    summary: "`errors.py` docstring count will be stale"
    location: "src/squadron/codehost/errors.py:3"
  - id: F043
    severity: pass
    category: coverage
    summary: "The Facts block matches the code"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:31-63"
  - id: F044
    severity: pass
    category: sequencing
    summary: "Test-with pattern and sequencing hold in Part 1"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:104-390"
---

# Review: tasks — slice 387

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $0.6782 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $0.5804 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 29 → 21 findings | $0.0035 |

## Findings

### [CONCERN] Commit markers after all twelve tasks, one on a commit with no test

Every task from 1 to 12 ends in a `**Commit**:` marker (lines 102, 121, 152, 183, 221, 249, 277, 298, 315, 339, 362, 390). The criterion calls for markers at working, tested points, not after every task. Task 9's marker (line 315) commits a fixture and README with no test that reads them; the first reader is Task 10.2. Suggested markers: after Task 1 (refactor, existing tests green), Task 4 (pure functions, tested), Task 7 (`pr_threads.py` and the postable shape complete) and Task 12 (adapter with fixtures and parsing). Fold Task 9 into Task 10 so its fixture commits with its test.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Twelve commit markers, including one at an untested point" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:102)

Every top-level task ends with a `**Commit**:` marker (lines 102, 121, 152, 183, 221, 249, 277, 298, 315, 339, 362, 390). The rule is to place them at working, tested points, not after every task. Task 9's commit (line 315) adds fixtures and a README row that no test reads until Task 10.2. Group the commits at points like: after Task 1 (the design requires its own commit), after Task 2, after Tasks 3-6 (the pure module), after Task 7, after Tasks 8-10 (adapter with fixtures), and after Tasks 11-12.

### [CONCERN] Budget edge cases for the unthreaded block are not specified

Task 6.1 requires the block to "never exceed `budget`" but says nothing about a budget too small for the first line plus `[]`. That can happen: the visible list is capped by count (`_MAX_RENDERED_FINDINGS = 200`, used at line 97), not by size, so long summaries can use most of the 65,536-character limit, while the comment at lines 18–20 says findings are kept well under it. The Rules require an explicit failure, not an overflowing block or a silent drop. Task 6.1 should say what happens (raise, or refuse the post with exit 1 before any write), and 6.2 should test it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Budget test cannot show ordering, and the too-small budget is undefined" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:246-247)

"A budget smaller than all entries → fails come first" cannot observe ordering. If no entry fits, no fail is included. The task also never says what `unthreaded_block` returns when even the first line with `omitted=N` exceeds the budget. Either return `None` with a logged WARNING or raise; silently dropping the list loses data. The test should use a budget that fits the fails but not the concerns.

### [CONCERN] The design's "visible list is whole" test case has no test

Design test case lines 724–725 require, for a block that would pass the host limit, that the body is under the limit, fails come first, `omitted=` is present, and the visible list is whole. Task 6.2 covers only the block. No task asserts that the visible text equals `compose_summary`'s output, or that the composed body is under 65,536 characters. Add that to 6.2, or to 13.3 in Part 2.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "No end-to-end test for the host-limit overflow (Part 2)" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:58-83)

The design test case (design lines 724-725) requires that when the block would pass the host limit, the body stays under it, fails come first, `omitted=` is correct, and "the visible list is whole." Part 1 Task 6.2 checks only the block against a budget. No task checks that the CLI computes the budget as `HOST_COMMENT_MAX_CHARS` minus the visible text and the reviewed marker (`...-2.md:47-49`), or that the visible list is unchanged. Add a case to Task 13.3.

### [CONCERN] Task 9 names no PR to capture from, and its README step does not fit the table

9.1 asks for "a public PR that has at least one resolved and one outdated thread" and names none. The Precondition names a scratch PR for Tasks 12 and 20 only. The README caveat (`tests/codehost/fixtures/gh/README.md:31-35`) says the populated fixture came from an unnamed public repository, so a junior has no source to check. 9.1 also asks for "the gh version" in the table, but the table has File, Command and Notes columns and one gh version at the top (`README.md:9`). Name a PR, or how to find one, and say where the version goes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 9 names no public PR and gives no fallback" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:305-307)

Task 9.1 needs "a public PR that has at least one resolved and one outdated thread" but names none. `tests/codehost/fixtures/gh/README.md:31-35` says the earlier populated fixture came from "a public repository" and does not name it, and the README forbids hand-written fixtures. Name a candidate or a search method, and say what to do if none exists: report it and stop Tasks 9 and 10.2 rather than substitute a made-up response.

### [CONCERN] `pr_threads.py` will likely pass ~300 lines, and the plan names no split

Tasks 3–6 put markers and finding id, placement, thread body, the plan and its dataclasses, and the unthreaded block in one module, which the design also lists as one file (design lines 141–150). The Rules require a split by concern, with a line under the task naming it, once a new module passes about 300 lines. From the listed functions I estimate it will pass that, but I could not measure before writing. Name the split up front (for example: markers and id; placement; plan and body; unthreaded block) so Task 19's size check has a decision to point at.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`pr_threads.py` will pass ~300 lines and no split is scheduled" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:123-141)

Tasks 3-6 all target `review/pr_threads.py`: markers and id, placement, thread body, matching and plan, and the unthreaded block. That is six concerns, and I expect the file to pass ~300 lines. The rule at lines 82-83 requires a split and a line under the task naming it, but none is planned, and Task 6 is where a junior would first notice. Decide the split now: for example `pr_threads.py` for markers and id, `pr_placement.py` for Task 4, and `pr_plan.py` for Tasks 5-6. The design names one module (design lines 141-150), so record the deviation there too.

### [CONCERN] Post-push and partial-match criteria have no test; 20.1 says Task 13 covers the push case

Design criteria 567–571 require that, when some findings match and others do not, the review holds only the unmatched ones, and that after a push an open thread within the margin suppresses a new finding's thread. Task 13.3 has neither case. Step 5's note says "CLI tests (Task 13) cover posting after a push", which the bullets at lines 58–84 do not support. Add both cases to 13.3. The push case needs a different id on an open thread within the margin, so it exercises the margin rule, not the id rule.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "No test for an open thread within the margin after a push" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md:214-218)

Design functional criterion 3 (design lines 570-571) requires that an open, non-outdated thread with a different id, whose host-reported line is within the margin of a new finding, suppress that finding's thread. Task 5.3 covers outdated-same-id, outdated-different-id, resolved-within-margin and two-threads, but not this case, which is the "posting after a push" case. Part 2 Task 13.3 does not add it (`...-2.md:68-71`), and walkthrough step 5 is not run live (`...-2.md:231`).

### [CONCERN] The review-payload criterion is tested only for its basic case

Design criterion 576–578 requires `commit_id == fetched.head_sha` "including when the operator is the PR author, when the live head differs, and when `record.head_sha` differs." 13.3 tests one case. The `record.head_sha` variant cannot occur on the real path: `resolve_head` returns the record's sha on every success and raises otherwise (`src/squadron/codehost/head_resolution.py:157-208`), as the Facts state. The task should say how that variant is tested (for example, calling `post_review` with a `FetchedRange` whose head differs) and name the author case.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The three `commit_id` conditions are not tested (Part 2)" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:61-63)

Design criterion (design lines 576-578) requires `commit_id = fetched.head_sha` "including when the operator is the PR author, when the live head differs, and when `record.head_sha` differs." Task 13.3 tests only the basic case. The "record differs" case does not arise through the real path, because `resolve_head` returns the record's head or raises (`src/squadron/codehost/head_resolution.py:157-208`), so the test must construct the record directly. The "live head differs" case is the one that would catch a regression to `_resolve_live_head`'s value.

### [CONCERN] Task 15.1 widens the JSON change from PR reviews to every targeted save

D14 (design lines 447–449) says the JSON "saved for a PR review gains" `pr`, `reviewed_sha` and descriptions. 15.1 sends `reviewed_sha` and every target's `frontmatter_fields()` into all targeted JSON saves. For slice, arch and step reviews that adds keys (`slice`, `targetKind`, `rulesSource`) and calls `resolve_reviewed_sha` on the JSON path, which the JSON branch does not do today (`src/squadron/review/save_target.py:159-160`; `src/squadron/review/persistence.py:1087-1089`). No success criterion needs it. Limit the change to PR targets, or amend D14 first.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The saved-JSON change is wider than the design (Part 2)" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:107-109)

Design D14 (design lines 447-449) adds `pr`, `reviewed_sha` and `description` to the saved JSON "for a PR review". Task 15.1 adds `description` inside `ReviewResult.to_dict()` (`src/squadron/review/models.py:461-472`), which every review uses, and writes `reviewed_sha` and the target's fields into every targeted JSON save, including slice and arch reviews. That changes another workflow's artifact. The BLOCKED rules treat a change of another slice's contract as a stop. Limit the additions to PR saves, or raise it with the Project Manager first.

### [CONCERN] Task 1.2 verification cannot pass as written

`git diff --stat` lists tracked changes only. After Task 1 creates `review_pr_post.py` (untracked), it shows `review_pr.py` alone, so "shows only the two source files changed" is false as written. Use `git status --short`, or `git add -N` first, so the new file is part of the check.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The `ChangedLines` docstring states the meaning the added-only mode reverses

The docstring says a path in `paths` with no entry in `ranges` "is wholly changed". Task 2 adds a mode where a deletion-only file has no entry and must mean "no added line", which Task 4.1 relies on. Both meanings sit on the same empty state of one class, and Task 2 does not update the contract. Task 2 should rewrite the docstring to name both modes.

Reviewer: haiku-xhigh, run 1

### [CONCERN] No reader for the reviewed marker, though 388 must tell a reviewed head from it

Task 3.1 defines `reviewed_marker(pr_key, sha)` with no parser, and 3.2 round-trips only the thread marker. The Integration criterion (design lines 613–615) requires 388 to "tell a reviewed head from the reviewed marker", and the design's Provides list names only `parse_thread_marker`. Part 2 Task 18.2 checks the reviewed marker "by prefix and key" (Part 2 line 192), so the shape has no single reader. Add `parse_reviewed_marker` beside `parse_thread_marker`, with a round-trip case in 3.2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 11 names no parse of the success response and tests none

11.1 says the method returns `PostedReview` but gives no step that reads the response's `id` and `html_url`. 11.2 tests the payload, argv, timeout and non-422 failures, not success. 12.2 then tests that `review-post.json` parses "to PostedReview (id, html_url). If the shape differs, fix the parser", a parser no step asked for. `open_pull_request` shows the pattern (`src/squadron/codehost/github_cli.py:375-386`: `_require_object`, `require_int`, `require_str`). Add the parse to 11.1 and a success case to 11.2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Saved-review errors have no named handler, so a bad file becomes a traceback

`SavedReviewError(ValueError)` is raised for a missing or invalid file, and for an unknown `--drop` id (16.1, lines 126–130). 17.2 does not say the command catches it, so it reaches Typer as an uncaught exception rather than the named message at exit 1. The pattern in the same command is `render_code_host_error` followed by `typer.Exit(code=1)` (`src/squadron/cli/commands/review_pr.py:253-255`). Name the handler in 17.2, and test that the message renders.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Severity direction is stated backwards, so placement can silently match nothing

Task 4.1 says severity comparisons go through the `Severity` enum "(lower-cased once, in one helper)". The enum values are upper-case (`src/squadron/review/models.py:34-40`), and `StructuredFinding.severity` is lower-case (`src/squadron/review/models.py:568`, `f.severity.value.lower()`). Read literally, the helper lower-cases the wrong side. Written as `Severity(s.lower())` it raises on every finding. Written as a comparison with `Severity.CONCERN`, it never matches, because `StrEnum` equality is case-sensitive, so no finding is placed or unthreaded. The task should name the direction: `Severity(finding.severity.upper())` in one helper. Task 7.1 (lines 254-255) and Part 2 Task 16.1 (`verdict_from_severities` over what remains) need the same conversion.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Summary-only finding id uses the cited path, which contradicts D15

Task 5.2 says a summary-only finding's id uses "the cited path". D15 (`project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:493-494`) uses the diff path when the cited path matches one, and the cited path only when none matches. For a finding cited as `foo.py` that matches `src/foo.py`, the task gives an id over `foo.py`, D15 gives one over `src/foo.py`, and D5 gives the same as D15 if the finding were placed. The same finding would then carry different ids in the list and as a thread. Make the task match D15.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Thread body imports `pr_comment`, which pulls the host's models into `pr_threads`

Task 5.1 (lines 188-189) makes the thread body use `neutralize_marker`, which lives in `pr_comment.py`. That module imports `squadron.codehost.models` (line 12), so `pr_threads.py` loads the host's models at import time. The design keeps `pr_threads.py` free of host imports (design lines 170-173). The import-boundary test checks direct imports only (`tests/codehost/test_import_boundaries.py:49-58`, `87-100`), so it passes and does not see this. Move `neutralize_marker` into `pr_threads.py` or a neutral module, and have `pr_comment.py` import it from there.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The "next to a deletion-only hunk" test cannot fail

Task 4.2 builds every placement case from hand-written `ChangedLines` "with no git". The exclusion of deletion-only hunks happens in Task 2's `added_only` parse, so a hand-written value never contains a deletion range. The case "next to a deletion-only hunk → outside-diff" therefore passes whether or not the exclusion works. Derive that case from `parse_hunk_headers(diff_text, added_only=True)` on a diff text; no git is needed.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Pending-review cleanup deletes every pending review on the scratch PR

The delete step is `DELETE .../reviews/{id}`, and nothing says where `{id}` comes from. The fallback lists every PENDING review visible to the operator and deletes each one, without checking what it is or limiting the delete to the review this task created. Take the id from the creation response (lines 372-373) and delete only that one. If the listing shows any other pending review, stop and report it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `errors[]` entries are objects, but the error type takes strings

`ReviewPostRejectedError` carries `errors: tuple[str, ...]` with "each entry in its message" (lines 284-286). Task 11.1 (lines 350-351) says "each `errors[]` entry". The only 422 fixture in the repo, `tests/codehost/fixtures/gh/rest-422.json:1`, has object entries `{"resource","field","code"}` with no `message`. The task does not say how an object becomes a string, and the no-silent-fallback rule forbids guessing. State the string form, and check it against both 422 fixtures Task 12 captures; the pending-review shape is not verified here.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The agent copy of the `pr` section is not updated

The skill's `## Subcommand: pr` documents `--post` and `--dry-run` and sets run rules, including "Pass `--post` only when the operator typed it" (lines 288-291). The design names only `docs/COMMANDS.md`, the README and `commands/sq/review.md` (design lines 81-82). Part 2 Task 18.3 (`...-2.md:193-198`) updates only `commands/sq/review.md`, and no test keeps the two copies in sync (`tests/cli/test_command_surface.py:28` checks only `review.md`). Add the skill to Task 18.3, or record why it is out of scope. As written, an agent reading the skill will not learn about `--inline`, `--from` or `--drop`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `--from` exits 0 on a FAIL verdict, which the LLD does not decide (Part 2)

Task 17.2 says "Decided: `--from` exits 0 after a successful post." The LLD is silent. Plain `--post` runs `_exit_on(result.verdict, outcome)` at the end of `review_pr` (`src/squadron/cli/commands/review_pr.py:541`), which exits 2 on FAIL (`src/squadron/cli/commands/review.py:506-507`). The same FAIL review posted with `--from` would exit 0. The `_exit_on` docstring (`review.py:490-496`) says downstream readers gate on the file, which may justify this, but the LLD should record it.

Reviewer: haiku-xhigh, run 2

### [NOTE] `plan_threads` does not check for a marker; the CLI is protected only by the adapter

5.2 says `existing` is "the operator's threads only", and rule 2 has no marker check. D6 says "the operator's own squadron threads", and design line 702 (a person's unmarked thread is ignored) has no unit case in 5.3. In the CLI flow the adapter's prefix filter means only marked threads reach `plan_threads`, and Part 2 13.3 covers the case at CLI level, so this is not a live bug. State in 5.2 that `existing` is marked squadron threads, and add the unmarked case to 5.3 so the rule does not depend on the caller.

Reviewer: haiku-xhigh, run 1

### [NOTE] A summary-only id uses the cited path; D15 uses the diff path when one matches

5.2 gives summary-only findings the id of "the cited path". D15 (design lines 493–494) uses the cited path only when no diff path matches, and otherwise the diff path, as D5 does. The two differ when a cited path is a suffix of the diff path (`foo.py` for `src/foo.py`), in the `no-line` and listed-path-without-hunk cases. Tools read these ids, so use the diff path when one matches.

Reviewer: haiku-xhigh, run 1

### [NOTE] `pr_threads.py` would depend on `codehost.models` through `neutralize_marker`

Task 5.1 has `pr_threads.py` import `neutralize_marker` from `pr_comment.py`, which imports `PullRequestRecord` from `squadron.codehost.models` (line 12). The import-boundary test checks direct imports only, so it passes. But the design says `pr_threads.py` "imports nothing from the adapter package", and at runtime it would load the adapter's models. Put the helper in a neutral module (for example `review/markers.py`) that both import.

Reviewer: haiku-xhigh, run 1

### [NOTE] The pinned error-class count and constructor need more than the count change

`test_the_error_table_covers_every_subclass` asserts 23 and an exact match with `vars(errors_module)`. `test_every_error_exits_one_and_is_logged` builds each class as `error_class("simulated failure")` (line 370). The Rules cover the count, but 8.1 does not say whether `errors` has a default. Without one, the two new parametrized rows raise `TypeError`. Add a case to `_instance` rather than a default `()`, which would let a 422 with no entries pass silently. `src/squadron/codehost/errors.py:3` also says "Twenty classes" (23 today); 8.1 can correct it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Tasks 10.1 and 11.1 cite pyright for a fake-host edit that pyright does not check

10.1 and 11.1 say to add the method to the fake host "(mechanical; pyright)". `pyproject.toml:111` sets `include = ["src"]`, so pyright does not check tests. `_FakeHost` exposes only `list_unresolved_discussions` (line 112), and no test calls the new methods through it. The step does nothing; drop it or state the real reason.

Reviewer: haiku-xhigh, run 1

### [NOTE] The Protocol in Task 5.2 may not satisfy strict pyright with a frozen dataclass (unverified)

`ExistingThread` declares plain attributes, and `ReviewThread` (Task 8.1) is a frozen dataclass with read-only fields. Pyright strict may reject the match. I could not run pyright in this review, so this is unverified. Declaring the members as read-only properties avoids the question either way.

Reviewer: haiku-xhigh, run 1

### [NOTE] The summary, with the reviewed marker, is written before the thread write

If the review post fails (a 422 for a pending review, or a timeout), the PR's summary already says this head was reviewed, and no thread exists. A rerun repairs it, with no duplicates, because no thread exists to match. But 388 skips any head whose reviewed marker exists, so the automated path never retries. D1 and D9 accept this ordering; its consequence for 388 belongs in 388's slice plan.

Reviewer: haiku-xhigh, run 1

### [NOTE] The conversion of `errors[]` entries to strings is not stated

`ReviewPostRejectedError.errors` is `tuple[str, ...]`, and 11.1 says each `errors[]` entry goes in the message. A REST 422's `errors` entries may be objects (with fields such as `resource`, `code`, `field`, `message`) rather than strings, and the task names no conversion. The 12.1 capture will show the real shape; the task should state the rule, for example use `message` when present and otherwise the entry's JSON. I have not checked a live response.

Reviewer: haiku-xhigh, run 1

### [NOTE] The unthreaded marker prefix is a literal, not a named constant

Task 3 names `THREAD_MARKER_PREFIX` and `REVIEWED_MARKER_PREFIX` so each shape is written once. Task 6.1 writes the unthreaded first line as a literal. The Rules say marker prefixes are defined once and referenced, and Part 2 Task 18.2 and the tests will need the same string. Name `UNTHREADED_MARKER_PREFIX` in 6.1.

Reviewer: haiku-xhigh, run 1

### [NOTE] `git diff --stat` does not list the new untracked file

Task 1.2's check misses the new untracked `review_pr_post.py`. Use `git status --short` as well.

Reviewer: haiku-xhigh, run 2

### [NOTE] A test comment names `_post_review`, which Task 1 renames

The comment "The exact marker _post_review builds" goes stale after Task 1.1. Update it as part of the mechanical move.

Reviewer: haiku-xhigh, run 2

### [NOTE] `ChangedLines` docstring is now wrong for `added_only` output

The docstring says a path with no ranges is "wholly changed." With `added_only`, a deletion-only path also has no ranges. Task 4.1 handles this correctly (lines 168-169), but Task 2 should update the docstring.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 8's commit message mixes a refactor with new feature code

"refactor: share the review-thread pager and add thread models" combines a behaviour-preserving pager extraction with new types and query fields. Two commits let the refactor be verified on its own.

Reviewer: haiku-xhigh, run 2

### [NOTE] The protocol's operation count is already off, and Task 11 does not update it

The docstring says "Eleven operations," but the protocol declares twelve methods besides the `runner` property (`protocol.py:46-124`). Task 10.1 (lines 323-324) asks for the count to be updated without giving a number, and Task 11.1 (lines 343-355) adds another operation with no docstring change. Set the number once, in the last task that adds an operation.

Reviewer: haiku-xhigh, run 2

### [NOTE] The fake-host edits are not needed for type checking

`_FakeHost` serves only `assemble_pr_metadata` (lines 107-113). Tests are not type-checked (`pyproject.toml` sets pyright `include = ["src"]`), so Task 10.1's "(mechanical; pyright)" reason (lines 329-330) and Task 11.1's fake-host bullet (line 354) do not require the new methods. Drop them or state why they are needed.

Reviewer: haiku-xhigh, run 2

### [NOTE] `list_marked_threads` must not reuse `to_discussions`

`to_discussions` skips resolved threads (lines 132-133). D7 requires resolved threads in `list_marked_threads`, so that operation must map raw nodes. Task 10.1 implies this (lines 320-322); say it outright.

Reviewer: haiku-xhigh, run 2

### [NOTE] Protocol attributes may not match the frozen dataclass (unverified)

`ExistingThread` is a Protocol with plain attributes, and `ReviewThread` is a frozen dataclass. I could not run pyright here. Declaring the members as read-only properties would avoid a possible mismatch.

Reviewer: haiku-xhigh, run 2

### [NOTE] Thread bodies have no length cap

D10 puts the full description in the thread body, with no cap. A description over 65,536 characters would fail the whole review post. D9's failure row covers this, and the summary is already written, so this is a note rather than a defect. The task could say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] The reviewed marker is written before the threads (Part 2)

The summary, which carries the reviewed marker, is written first. If the review post is then rejected, the marker says the head was reviewed. A human re-run continues the work (D6), but Part 2's 388 reads the marker and will not. This is a concern to record for 388 in the design (design lines 403-405).

Reviewer: haiku-xhigh, run 2

### [NOTE] "Nearest the span" is not defined

The task does not say whether distance is measured to the nearer end of the span or to its start. Tests at lines 174-175 depend on the answer.

Reviewer: haiku-xhigh, run 2

### [NOTE] `errors.py` docstring count will be stale

The docstring says "Twenty classes" and will be out of date after two new error classes. Task 8.1 does not mention it.

Reviewer: haiku-xhigh, run 2

### [PASS] The Facts block matches the code

Checked: the post step at `review_pr.py:204-305`; no test patches a moved name; `REVIEW_THREADS_QUERY` has no `id` or `isOutdated` (`github_queries.py:39-50`); `_run_gh` already takes `stdin` (`github_cli.py:537-544`); `_classify_http_status` keeps only `message`; the 422 special case in `open_pull_request` (`github_cli.py:365`); the fake runner's first-match and `-X POST` markers; `fetched.head_sha == record.head_sha` (`head_resolution.py:157-208`); the two `compute_changed_lines` call sites in `gating_scope.py`; the `MAX_DISCUSSION_PAGES` warning test (`tests/codehost/test_github_cli.py:380-390`); `verdict_from_findings` (`parsers.py:155`); `to_dict` without `description` (`models.py:461-472`); and the JSON branch ignoring the target (`persistence.py:1087-1089`). The frontmatter dependencies match the design.

Reviewer: haiku-xhigh, run 2

### [PASS] Test-with pattern and sequencing hold in Part 1

Each implementation task has its tests in the same top-level task or the next one (Task 9 to 10.2, Task 12.1 to 12.2). Each task's inputs are created by an earlier task. The one out-of-order item is the Precondition scratch PR, which Task 12 needs and which the Project Manager must push.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 28696 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 104
- Tokens — prompt / cached / cache write / completion / reasoning: 6587195 / 6125195 / 461910 / 312585 / not computed
- Duration: 1228.6 s
- Cost: $1.26
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Resolved in place in `387-tasks.inline-review-threads-on-the-pr-1.md` and `-2.md`. Part 1 task numbers are unchanged; Part 2's Task 13 is split into 13.1-13.6 with two commits.

1. Fixed: markers removed after Tasks 3, 5 and 9 (Task 3 commits with 4, 5 with 6, the Task 9 fixture with Task 10's tests).
2. Fixed: 6.1 raises `UnthreadedBudgetError` when even the empty block does not fit; Task 13 refuses the post on it; 6.2 tests a budget that fits the fails only, and a too-small budget.
3. Fixed: Part 2 13.4 tests the composed body under the host limit, with the full visible list and fails first.
4. Fixed: 9.1 names a search method (`cli/cli` merged PRs), puts the source and any differing gh version in the row's Notes, and stops with `BLOCKED:` rather than hand-writing a fixture.
5. Fixed: the module split is decided up front (Part 1 "Module layout": `pr_markers`, `pr_thread_placement`, `pr_threads`, `pr_unthreaded`); Task 18.3 records it in the LLD.
6. Fixed: 5.3 adds the open, different-id, moved-within-margin case and the partial match; 13.6 adds both at CLI level; Task 20's step 5 note now points at those tests.
7. Fixed: 13.6 tests the operator-as-author and live-head-differs cases, and the record-differs case by calling `post_review` directly, with the reason.
8. Fixed: Task 15 limits `pr` and `reviewed_sha` to PR saves through a `json_fields` keyword only `_save_pr` passes; `description` in `to_dict()` is stated as the one shared serializer.
9. Fixed: 1.2 uses `git status --short`.
10. Fixed: Task 2 rewrites the `ChangedLines` docstring for both modes.
11. Fixed: Task 3 adds `parse_reviewed_marker` with a round-trip test; 13.4 and 18.2 use it.
12. Fixed: 11.1 names the success parse (`_require_object`, `require_int`, `require_str`); its test is 12.2 against the captured response.
13. Fixed: 17.2 catches `SavedReviewError` around load and drop, prints it and exits 1; 17.3 asserts the message names the keys or the id.
14. Fixed: `StructuredFinding.level` (`Severity(self.severity.upper())`) is the one conversion, used by placement, the unthreaded block and `--drop`.
15. Fixed: 5.2 takes the summary-only id over the diff path when exactly one matches, else the cited path, else `""`; 5.3 tests it.
16. Fixed: `neutralize_marker` moves to `pr_markers.py` and `pr_comment.py` imports it; the thread modules import neither `codehost` nor `pr_comment` (Task 19 checks).
17. Fixed: 4.2 builds the deletion-only case from `parse_hunk_headers(..., added_only=True)`.
18. Fixed: 12.1 deletes only the pending review it created, by the id kept from its response, and stops with `BLOCKED:` if another is pending.
19. Fixed: Task 8 defines the string form of an `errors[]` entry in one helper (string, `message`, else sorted JSON) and tests it on `rest-422.json`; 12.2 checks both new 422 fixtures.
20. Fixed: 18.3 updates `commands/agents/sq-review/SKILL.md` alongside `commands/sq/review.md`.
21. Fixed: 17.2 keeps exit 0 after a successful `--from` post and records it as one line in the LLD's D14; 17.3 tests a FAIL verdict exiting 0.
22. Note, no change: `existing` is the operator's marked threads by the adapter's filter, and 13.6 covers the unmarked case at CLI level.
23. Note: fixed with 15.
24. Note: fixed with 16.
25. Note, no change: the Rules' mechanical-update rule covers the error-table count and constructor.
26. Note: the fake-host bullets in 10.1 and 11.1 are removed (pyright does not check tests).
27. Note, no change: left to pyright at implementation.
28. Note, no change: D1 and D9 accept the order; its consequence belongs to 388's design.
29. Note: fixed with 19.
30. Note, no change.
31. Note: fixed with 9.
32. Note, no change: covered by the mechanical-update rule.
33. Note: fixed with 10.
34. Note, no change.
35. Note: 11.1 now updates the protocol's operation count, in the last task that adds an operation.
36. Note: fixed with 26.
37. Note, no change: 10.1 already says it parses raw page nodes.
38. Note, no change: same as 27.
39. Note, no change: D9 covers a rejected post.
40. Note, no change: same as 28.
41. Note, no change.
42. Note, no change: covered by the mechanical-update rule.
43. Pass.
44. Pass.
45. Fixed: Task 13 is split into reads/plan/summary/dry run (13.3-13.4, own commit) and writes/counts/D9 (13.5-13.6, own commit).
46. Fixed: 13.3 states the budget, including the two joining newlines; 13.4 asserts the composed body's length and whole visible list.
47. Fixed: same as 7.
48. Fixed: same as 6.
49. Fixed: same as 8.
50. Fixed: same as 13; Pydantic errors are converted to `SavedReviewError` inside the loader, and 16.2 tests a wrong-typed `number`.
51. Fixed: 13.4 asserts no block when there is none, the reasons in the counts line, and the reviewed marker via `parse_reviewed_marker` plus the substring `find_marked_comments` matches.
52. Fixed: 13.2 moves 384's helpers into `tests/cli/pr_post_support.py` (import-only change to 384's files; the Rules now say "assertions unchanged") and requires `pr_review_repo` in new modules.
53. Fixed: the JSON key is exactly `reviewed_sha`; the "same keys as the markdown" wording is gone.
54. Fixed: same as 14; `PostableReview.verdict` and the loaded verdict are `Verdict`.
55. Fixed: `saved_pr_review.py` formats no key; the CLI compares the four fields and names keys through `pr_key(...)` in `codehost/models.py`, which `PullRequestRecord.key` returns.
56. Fixed: 18.1 states each marker's match rule as the code applies it (prefix, contains, inside the summary).
57. Intended: hidden-list ids serve tools reading the PR after a post (D15); `--drop` serves a judge reading the saved file before it (D14), so the two never meet.
58. Fixed: 17.1 also refuses `--output`, `--output-path`, `--reviews-dir`, `--json` and `--no-save` with `--from`, detected with `ctx.get_parameter_source`.
59. Fixed: 17.2 names the branch point, before the `try` that resolves and calls `assemble_pr_metadata`; 17.3 scripts no discussions query.
60. Fixed: 13.4 parametrizes 384's three reads failing under `--inline`; 13.6 parametrizes timeout, unreachable, 5xx, rate limit and lost auth on the review post.
61. Fixed: Task 20 runs step 9 before step 6 and checks that step 6 clears both; 18.1 and the LLD's D12 (18.3) state it.
62. Fixed: step 8 runs on the same scratch PR (the summary updates in place), and the Precondition says one PR covers the whole live run.
63. Note, no change.
64. Note: 16.2 now writes the pre-slice fixture as `json.dumps(result.to_dict())`.
65. Note: fixed with 58 and 59.
66. Note, no change: D14 decides it.
67. Note: 13.5 says write 2 is built after write 1 returns, since its body links write 1's URL.
68. Pass.
69. Pass.
70. Pass.
71. Note: Task 19's bullet now names the five new modules and `pr_comment`.
72. Note: 18.4 says to create the `### Added` section.
73. Note: fixed with 14.
74. Note, no change.
