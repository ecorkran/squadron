---
docType: review
layer: project
reviewType: slice
slice: inline-review-threads-on-the-pr
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261221
dateUpdated: 20261221
reviewedSha: 5669ae0fc05436cb03d1d06398d3740fb0245cb3
reviewedBlob: a261b0733fd0115d8fb198012ed7417a529fa5c5
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md"
    chars: 25317
    sha256: 1a464aba5a7aacde98256c6036d9a50c35826ac78c7adc5472be979f65e18a2b
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
    chars: 29002
    sha256: d2480b1bdce9cc925ea7d3576dafc53ad4f373cd5be3a08587da5a6b84505ed6
    whole: true
filesRead:
  - "src/squadron/codehost/protocol.py"
  - "src/squadron/codehost/models.py"
  - "src/squadron/codehost/errors.py"
  - "src/squadron/codehost/github_cli.py"
  - "src/squadron/codehost/github_queries.py"
  - "tests/codehost/fake_runner.py"
  - "src/squadron/codehost/github_parse.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/review/pr_comment.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/addressed/verification.py"
  - "tests/codehost/test_import_boundaries.py"
  - "src/squadron/cli/commands/pr.py"
  - "src/squadron/review/rounds/gating_scope.py"
  - "tests/cli/test_review_pr.py"
  - "src/squadron/codehost/refs.py"
  - "tests/codehost/fixtures/gh/rest-422.json"
  - "project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "tests/docs/test_pr_doc_examples.py"
  - "src/squadron/review/review_client.py"
searches:
  - "list_files src/squadron/codehost/**/*.py in ."
  - "list_files src/squadron/review/**/*.py in ."
  - "list_files src/squadron/cli/commands/review*.py in ."
  - "list_files tests/codehost/**/* in ."
  - "list_files project-documents/user/architecture/380-* in ."
  - "list_files project-documents/user/slices/38* in ."
  - "grep 387|inline|thread|host writes|Notes in project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep def (location_path|location_span|paths_match|compute_changed_lines|parse_hunk_headers)|CHANGED_LINES_MARGIN|class StructuredFinding|location_verified|severity_order|SEVERITY_ORDER|class Severity|\\bpass\\b.*severity|severity.*\\bpass\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep review_pr|_post_review|_resolve_live_head|_UNUSED_REMOTE_NAME|compose_comment|marker_for in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def render_code_host_error|def code_host_logging|def resolve_and_fetch_pull_request in /Users/manta/source/repos/manta/squadron/src"
  - "list_files {docs/PR-MARKERS.md,docs/COMMANDS.md,commands/sq/review.md,CHANGELOG.md,DEVLOG.md,README.md,commands/sq/*.md} in /Users/manta/source/repos/manta/squadron"
  - "grep def run_git|timeout in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep def find_marked_comments|def list_unresolved_discussions|implements CodeHost|: CodeHost\\b in /Users/manta/source/repos/manta/squadron"
  - "grep parse_hunk_headers|compute_changed_lines|deletion|count 0|\\(\\d+, \\d+\\)\\] in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^class \\w*(Host|Fake)\\w*|def (serves_host|fetch_pull_request_refs|branch_exists|default_branch)\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep structured_findings|reviewThreads|isResolved|Eleven|eleven operations|Twenty classes in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/cli/test_review_pr*.py in /Users/manta/source/repos/manta/squadron"
  - "grep CodeHost|location_verified|_resolve_pr_max_bytes|cwd= in /Users/manta/source/repos/manta/squadron/tests/pipeline/fix_fetch_helpers.py"
  - "grep \"--post\"|--post|_post_review|dry_run=True|\"--dry-run\" in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep --post in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep RefAdjustment\\(|head_sha=|def fetch_and_range|used_sha|expected_head_sha in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/refs.py"
  - "grep fetched\\.head_sha|fetched\\.base_sha|reviewed_sha|head_sha in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "list_files src/squadron/codehost/**/*.py in ."
  - "list_files src/squadron/cli/commands/review_pr*.py in ."
  - "list_files src/squadron/review/**/*.py in ."
  - "list_files tests/codehost/**/* in ."
  - "list_files docs/PR-MARKERS.md in ."
  - "grep review_pr|_post_review|_resolve_live_head|_UNUSED_REMOTE_NAME|pr_comment in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def location_path|def location_span|def paths_match|location_verified|UNVERIFIED|\"unverified\"|class StructuredFinding|class ReviewResult|def structured_findings|severity|_SEVERITY|VALID_SEVERITIES in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep monkeypatch\\.setattr\\(|patch\\(\\s*\"squadron\\.cli\\.commands\\.review_pr|from squadron\\.cli\\.commands\\.review_pr import|review_pr\\._ in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "list_files tests/**/test_review_pr_post*.py in ."
  - "grep ^from squadron|^import |review_pr|_post_review|_resolve_live_head in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_post.py"
  - "grep used_sha|reported_sha|RefAdjustment\\(|PullRequestHeadUnavailableError\\(|def fetch_and_range|expected_head_sha in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/refs.py"
  - "grep _post_review|review_pr_post|_resolve_live_head|post_comment|update_comment in /Users/manta/source/repos/manta/squadron/src"
  - "grep def resolve_head|RefAdjustment|is_ancestor|return |expected in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/head_resolution.py"
  - "grep 387|inline|Inline in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "list_files project-documents/user/slices/38[78]*.md in ."
  - "grep def render_code_host_error|def code_host_logging|fix_hint in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/pr.py"
  - "grep REVIEW_THREADS_QUERY|isResolved|COMMANDS\\.md|commands/sq/review|README|_SEVERITY_ORDER|parse_hunk_headers|compute_changed_lines\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"--post\"|'--post'|post_comment|--dry-run in /Users/manta/source/repos/manta/squadron/tests"
  - "grep REVIEW_THREADS_QUERY|MAX_DISCUSSION_PAGES|list_unresolved|reviewthreads|query.*==|assert .*query in /Users/manta/source/repos/manta/squadron/tests"
  - "grep delet|count.?0|-U0|c \\+ 1|\\(\\s*\\d+,\\s*\\d+\\s*\\) in /Users/manta/source/repos/manta/squadron/tests/review/rounds/test_changed_lines.py"
  - "grep verify_location|check_locations|location_verified|cwd= in /Users/manta/source/repos/manta/squadron/src/squadron/review"
turns: 86
promptTokens: 3530814
cachedTokens: 3153435
cacheWriteTokens: 377317
completionTokens: 259706
durationSeconds: 1170.5
costUsd: 0.953981
runId: run-20261221-p4-0ff48154
squadronVersion: 0.25.18
findings:
  - id: F001
    severity: concern
    category: error-handling
    summary: "D9's 422 hint sends the operator to a re-run that cannot clear a pending review"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:309"
  - id: F002
    severity: concern
    category: error-handling
    summary: "A refused `compute_changed_lines` logs at DEBUG, but D9 requires a WARNING"
    location: "src/squadron/review/rounds/changed_lines.py:112"
  - id: F003
    severity: concern
    category: consistency
    summary: "`list_marked_threads` matches \"contains,\" but the published contract says \"starts with\""
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:282-283"
  - id: F004
    severity: concern
    category: integration
    summary: "388 needs a per-head-sha \"already reviewed\" signal that this contract does not give when no thread is posted"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:372-374"
  - id: F005
    severity: concern
    category: verification
    summary: "Test Cases omit three placement rows that normal PR reviews reach"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:462-487"
  - id: F006
    severity: concern
    category: consistency
    summary: "The architecture still says host writes stay \"exactly two,\" and D1's edit list does not name that sentence"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:185-186"
    conflictsWith: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Overweight: cut the body-length guard, and state the order of the thread cap"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:216-218"
    conflictsWith: "project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - id: F008
    severity: concern
    category: correctness
    summary: "D8 posts at the host-reported head, but the diff and the placed lines come from the fetched head"
    location: "src/squadron/codehost/refs.py:105"
  - id: F009
    severity: concern
    category: architecture-boundary
    summary: "The import-boundary test fails on the design's own `pr_threads.py` import"
    location: "tests/codehost/test_import_boundaries.py:87-100"
  - id: F010
    severity: concern
    category: idempotency
    summary: "The second-post success criterion cannot hold, because each post is a fresh model run"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:389-390"
  - id: F011
    severity: concern
    category: verification
    summary: "Walkthrough step 3 reads the PR's first review comment, which may be a person's"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:445"
  - id: F012
    severity: concern
    category: integration
    summary: "Squadron's own open threads come back to the reviewer as \"Unresolved discussions\""
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:364-380"
  - id: F013
    severity: concern
    category: architecture-boundary
    summary: "`paths_match` couples PR placement to the findings-addressed gate"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:103-104"
  - id: F014
    severity: concern
    category: correctness
    summary: "Thread lookup matches by substring, so PR #4 sees PR #42's threads"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:151"
  - id: F015
    severity: concern
    category: correctness
    summary: "`--no-tools` reviews check citations against the operator's checkout, so D3 drops findings on files the PR adds"
    location: "src/squadron/cli/commands/review_pr.py:507"
  - id: F016
    severity: concern
    category: scope
    summary: "Margin placement goes beyond the plan entry, and the change is not recorded"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:213"
    conflictsWith: "project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - id: F017
    severity: concern
    category: error-handling
    summary: "Review POST failure modes are not enumerated beyond 422 and timeout"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:304-310"
  - id: F018
    severity: concern
    category: proportionality
    summary: "Overweight: restated sections and an unneeded truncation"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:331"
  - id: F019
    severity: concern
    category: correctness
    summary: "Outdated threads match only by finding id, and the id includes text the design says changes between runs"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:242"
  - id: F020
    severity: note
    category: consistency
    summary: "The placement rule for `location_verified` differs from the gate it cites"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:209"
  - id: F021
    severity: note
    category: consistency
    summary: "D5 includes category in the finding id, but D6 rejects category matching"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:242-243"
  - id: F022
    severity: note
    category: consistency
    summary: "The model's finding has `summary`, not `title`"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:242-243"
  - id: F023
    severity: note
    category: under-specification
    summary: "The shared severity order and marker neutralization are private to `pr_comment.py`"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:332"
  - id: F024
    severity: note
    category: docs
    summary: "Docstring counts will go stale"
    location: "src/squadron/codehost/protocol.py:3"
  - id: F025
    severity: note
    category: docs
    summary: "The dependencies frontmatter omits 917"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:6-10"
  - id: F026
    severity: note
    category: verification
    summary: "\"384's three post test files\" is two"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:361-362"
  - id: F027
    severity: note
    category: under-specification
    summary: "`compute_changed_lines` needs a named opt-in form, and the default must stay"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:64-65"
  - id: F028
    severity: note
    category: under-specification
    summary: "The result of `parse_thread_marker` on a non-squadron body is unspecified"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:120"
  - id: F029
    severity: note
    category: verification
    summary: "The host-call timeout NFR is not restated with its value"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:313-314"
  - id: F030
    severity: note
    category: under-specification
    summary: "The two review-thread listings share a query but not a loop"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:284-286"
  - id: F031
    severity: pass
    category: architecture-boundary
    summary: "The adapter additions follow the protocol rules"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:268-291"
  - id: F032
    severity: pass
    category: correctness
    summary: "Reads precede writes, and the summary-first order matches the current post step"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:145-165"
  - id: F033
    severity: note
    category: verification
    summary: "Migration plan: wrong test count, and the claimed proof is off"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:361"
  - id: F034
    severity: note
    category: test
    summary: "Test Cases: an example scenario that git cannot produce"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:468"
  - id: F035
    severity: note
    category: lifecycle
    summary: "Threads stack across pushes; record the outcome"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:75-76"
  - id: F036
    severity: note
    category: consistency
    summary: "`location_verified` of `None` is accepted; 954's gating rule requires `True`"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:209"
  - id: F037
    severity: note
    category: under-specification
    summary: "Under-specified seams"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:64-65"
  - id: F038
    severity: note
    category: naming
    summary: "`finding.title` is named `summary` in the code"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:242"
  - id: F039
    severity: note
    category: nfr
    summary: "Restate the timeout NFR with its value"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:313-314"
  - id: F040
    severity: note
    category: structure
    summary: "Post-move file sizes"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:66"
  - id: F041
    severity: note
    category: verification
    summary: "The walkthrough's marker check may read someone else's comment"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:445"
  - id: F042
    severity: note
    category: contract
    summary: "Concurrent double post: report the duplicate threads"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:479-480"
  - id: F043
    severity: note
    category: integration
    summary: "Squadron's own threads become prompt input on the next review"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md#integration-points"
  - id: F044
    severity: pass
    category: verification
    summary: "Existing-code claims that hold"
    location: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:92-105"
---

# Review: slice — slice 387

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 26 findings | $0.4553 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $0.4945 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 26 → 19 findings | $0.0041 |

## Findings

### [CONCERN] D9's 422 hint sends the operator to a re-run that cannot clear a pending review

Description: Row 309 says a rejected review gets "a hint to re-run or post without `--inline`." The case the design itself tests (lines 485-486, the operator already has a pending review) is not cleared by re-running. Only the operator can submit or discard that pending review on GitHub, so the hint must say so. Keep the 422 message verbatim, as the row already does.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The rejection message cannot carry the host's reason, and "re-run" cannot fix a rejected line" (src/squadron/codehost/github_cli.py:651)

D7 (line 289) and D9 (line 309) say a 422 becomes `ReviewPostRejectedError` "carrying the host's message," with a hint to "re-run or post without `--inline`." `_classify_http_status` reads only the top-level `message` (line 651). The one captured 422 in the repo (`tests/codehost/fixtures/gh/rest-422.json:1`) has a generic top-level message ("Validation Failed") and puts the specifics in `errors[]` (`resource`, `field`, `code`). The classifier drops `errors[]`, so the operator sees "Validation Failed" and cannot tell which line was refused. The review-comment 422 shape is still to be captured (D7, lines 290–291), but the classifier's use of `message` alone is visible in the code today. A refused line is also deterministic: the same ReviewResult on the same diff gets the same 422, so re-running does not help. The only remaining remedy is `--post` without `--inline`, which drops every thread. Fix: carry `errors[]` in the error, and have the hint distinguish a pending review (re-run helps, test line 485–486) from a refused line (it does not).

### [CONCERN] A refused `compute_changed_lines` logs at DEBUG, but D9 requires a WARNING

Description: Row 307 (`compute_changed_lines` returns None) is required by line 312 to be "logged once at WARNING or above by the adapter," and by line 404 to assert a WARNING. This function is not the adapter. When git refuses (for example an unknown ref), it returns None and logs at DEBUG (changed_lines.py:111-113). Only timeouts reach a WARNING, from `run_git`'s bounded helper. Add a WARNING at the call site for the None case, or drop this row from the WARNING assertion.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D9 says every row is logged at WARNING by the adapter; the changed-lines row logs at DEBUG" (project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:307)

Row 307 (`compute_changed_lines` returns `None`) is not an adapter failure. `compute_changed_lines` logs at DEBUG and returns `None` (`src/squadron/review/rounds/changed_lines.py:112`). Criterion line 404 asserts a WARNING line for every D9 row, so that row fails as the code stands. The architecture requires a WARNING-or-higher line for each named failure (arch lines 137–141). Fix: the post step logs the range at WARNING, and line 312 should name it as the logger for this row.

### [CONCERN] `list_marked_threads` matches "contains," but the published contract says "starts with"

Description: D4 (lines 236-237) says a thread is squadron's "when its first comment starts with the marker, whoever the author is," and tools outside squadron will read that rule. D7 (lines 282-283) defines the adapter filter as "contains `marker`." A person's opening comment that quotes a squadron marker then counts as squadron's, in the adapter and in 388's use of `list_marked_threads`. Anchor the filter at the start of the body, and have `parse_thread_marker` use the same rule.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The published contract says "starts with"; the lookup matches "contains"" (project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:282)

D4 (lines 236–237) says a thread is squadron's when its first comment starts with the marker, and that is the wording `docs/PR-MARKERS.md` will publish for 388 and outside tools. D7 (line 282) says the adapter returns threads whose first comment contains the marker, and the GitHub code does the same (`github_cli.py:309`). A person who quotes the marker mid-comment is then treated as squadron's by the lookup but not by the contract. Fix: state one rule in both places (anchored at the start of the first line), and have `parse_thread_marker` apply it.

### [CONCERN] 388 needs a per-head-sha "already reviewed" signal that this contract does not give when no thread is posted

Description: The plan's 388 entry reviews "each [open PR] whose head sha has no squadron review yet" and "consumes 387's markers to know what is already reviewed." This design says a review with no placeable finding leaves only 384's summary, whose marker has no sha, and leaves the decision to 388. A PR whose reviews produce only summary-level findings never shows a sha, so `sq pr watch` would re-run the model on each poll, which 388's own risk entry names as unbounded spend. The signal must be decided before 388 starts. The options are a sha-bearing marker on the no-thread path (which needs a decision, because 384's summary marker is frozen), or reading the reviewed sha from 384's summary body (`**Reviewed:** \`…\``, pr_comment.py:63-64) together with thread markers. The 388 entry needs amending either way.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The 388 integration is left open where 388 expects 387 to decide" (project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:372-374)

388's plan entry says it reviews "each one whose head sha has no squadron review yet" and "consumes 387's markers to know what is already reviewed" (plan lines 275–276, 291–292). A review with no placeable finding writes only 384's summary marker, which carries no sha (lines 372–374). The design defers the question to 388, but 388 cannot answer it from 387's markers: a summary-only run posts no review, so nothing 387 writes carries the sha. 384's marker must not change (line 81), so the signal has to come from elsewhere. Fix: name the signal in this doc (for example, a sha-bearing marker on a review that 387 posts only when there are no threads, which D1 currently rejects), or change 388's plan entry.

### [CONCERN] Test Cases omit three placement rows that normal PR reviews reach

Description: The D3 rows for `pass` severity (not-a-problem), a location with no line (`path#symbol` or bare path, no-line), and no location or the unverified sentinel (no-location) have no Test Cases line. `path#symbol` citations and location-less findings are common in model output, and a `pass` finding that gets a thread would reach the PR. Add one line each: pass → summary only, `not-a-problem`; `path#symbol` on a changed file → summary only, `no-line`; no location or `UNVERIFIED` → summary only, `no-location`. Also line 468 describes diff headers (`a/foo.py`, `b/foo.py`), but changed paths come from `--name-only` and carry no `a/` or `b/`. Name two changed files that share a basename instead.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Test Cases omit the three most common summary-only reasons" (project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:462-487)

The D3 rows for `not-a-problem` (severity `pass`), `no-location` (no location, the `unverified` location, or no path), and `no-line` (bare path or `path#symbol`) have no test line. The model emits all three in ordinary reviews, so this is normal-use coverage. Add one line each: a `pass` finding → summary only, `not-a-problem`; an `unverified` location → summary only, `no-location`; `src/foo.py#bar` → summary only, `no-line`.

### [CONCERN] The architecture still says host writes stay "exactly two," and D1's edit list does not name that sentence

Description: D1 names the architecture's "operation list and posting paragraph" as edits. The PR-base paragraph still says "so the initiative's host writes stay exactly two: a comment and a PR" (380-arch line 330), which 387's review write contradicts. The slice plan's Notes already say "exactly three." The Anticipated Slices list (380-arch lines 339-357) also omits 387 and 388, and the operation list (lines 76-82) does not name the two new operations, though lines 69-74 say they were added. The edit list should cover all three.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Host writes: the architecture still says "exactly two"" (project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:185-186)

D1's edit list covers the slice plan, its Notes line, the architecture's operation list and its posting paragraph. The architecture's PR-base paragraph still says "the initiative's host writes stay exactly two: a comment and a PR" (arch line 330). The plan's notes already say three (plan lines 367–368). Add that line to the edit list.

### [CONCERN] Overweight: cut the body-length guard, and state the order of the thread cap

Description: `MAX_THREAD_BODY_CHARS` and its cut line (line 331) guard GitHub's 65,536-character comment limit. Nothing this slice produces approaches that size, and test line 484 exists only for it. Cut both. The `MAX_INLINE_THREADS` cap, its `over-limit` reason, the sort, and test line 472 (lines 216-218) are for a case this slice does not have unless a real PR yields more than 50 placeable findings. Defer them, or keep them with an explicit order. If kept, the cap must apply after the already-posted filter. Otherwise a finding from a new push that ranks 51st never gets a thread, which breaks walkthrough step 5 (lines 454-456). Also split `pr_threads.py`, which covers eight responsibilities, if it approaches the ~300-line guideline.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The 50-thread cap conflicts with the success criterion that every unmatched finding gets a thread" (project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md:216-218)

D3 caps posting at 50 threads per run, most severe first, and the rest become `over-limit`. The design does not say whether already-posted threads count toward the cap. Read as written (cap applied to placeable findings), the same lowest ten findings get no thread on every run, which contradicts line 391–392 ("a finding with no matching thread gets one"). Read the other way (cap over new threads only), the cap is still a limit the plan does not give: the plan's criterion says "a finding located in the diff appears as a thread on that file and line" (plan lines 256–257). Either drop the cap, or record it as a plan change and state the order: dedupe first, then cap over new threads. Add a test line for a second run after the cap.

### [CONCERN] D8 posts at the host-reported head, but the diff and the placed lines come from the fetched head

Description: D8 (design lines 296-299) says `commit_sha` is `record.head_sha`, "the commit the findings' lines refer to." The review diff is `fetched.diff_range` (review_pr.py:386), and `fetch_and_range` sets `FetchedRange.head_sha` to the sha it actually fetched (refs.py:105). When the fetch records a `RefAdjustment` ("advanced since resolution", refs.py:206-211), the placed lines belong to `fetched.head_sha`, but the review would be posted with `commit_id` set to the older `record.head_sha`. GitHub then rejects the lines or places them wrongly. Use `fetched.head_sha` for `commit_sha` and the marker's `sha=`, and pass it into the post step. The architecture (380-arch lines 248-249) takes the record's sha as the reviewed sha, so this is inherited, but the design should name the case.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The import-boundary test fails on the design's own `pr_threads.py` import

Description: Design lines 118, 137-140 and 410-411 say `review/pr_threads.py` imports `PullRequestRecord` and that the boundary test passes. The guard fails any `review/` module importing `squadron.codehost` except `pr_comment.py` importing `squadron.codehost.models` (lines 93-96). `test_pr_comment_imports_only_pull_request_record` (lines 103-114) pins that single exception to `pr_comment.py`. As written, `pr_threads.py` breaks the suite. Either add `pr_threads.py` to the exception with the same one-symbol pin, or have it take `record.key` as a string and say which. The architecture (380-arch lines 110-111) permits the import, so the gap is with 384's narrower guard.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The second-post success criterion cannot hold, because each post is a fresh model run

Description: Criterion 389-390 requires a second post at one sha to record "one write (the summary update) and no review post." D6 (line 250) says each post runs a new review whose findings come back "with a different number and often different wording." D6 matches only a repeat with the same id (which needs identical wording, lines 242-245) or the same path within three lines. A second run that places one finding a few lines away, or on a new path, posts a review. Walkthrough step 4 hedges ("for findings the second run repeats," lines 452-453), and lines 163-165 say a re-run "posts only the threads," which is also not guaranteed. The plan says "leaves the same threads." Restate the criterion as: no thread for any finding that matches under D6, with a review posted only for unmatched placeable findings, and make the walkthrough agree.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Walkthrough step 3 reads the PR's first review comment, which may be a person's

Description: `gh api repos/<owner>/<repo>/pulls/<n>/comments --jq '.[0].body' | head -1` returns the oldest review comment on the PR. On any PR with earlier human review comments it shows the wrong comment, and the operator will conclude the marker is missing. Filter on the marker, for example `--jq '[.[] | select(.body | startswith("<!-- squadron-finding:"))][0].body'`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Squadron's own open threads come back to the reviewer as "Unresolved discussions"

Description: After this slice ships, every later `sq review pr` (with or without `--post`) calls `list_unresolved_discussions` (review_pr.py:69) and renders each open thread into the prompt (review_pr.py:72-73). Squadron's own threads are open review threads, so they become the "previous reviewers" input the architecture describes (380-arch lines 181-182). Two defects follow from shared code. The hidden marker line goes into the prompt, since `to_discussions` does not strip it (github_parse.py:137-140). An outdated thread renders as `path:0`, because `to_discussions` maps a null line to 0 (github_parse.py:138). Decide whether the prompt excludes squadron-marked threads, and say so under Integration Points.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `paths_match` couples PR placement to the findings-addressed gate

Description: Placement and the already-posted rule would import `paths_match` from `review/addressed/verification.py`, which is the judge gate's module. PR placement would then change whenever that module does. `location_path`'s docstring (review/parsers.py:287-289) says how a location is read belongs in a shared review-domain module, and warns against a second copy. Move `paths_match` beside `location_path` and depend on that.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Thread lookup matches by substring, so PR #4 sees PR #42's threads

The data flow calls `list_marked_threads(record, marker=THREAD_MARKER_PREFIX + key)`. The adapter matches with `marker in body` (`src/squadron/codehost/github_cli.py:309`). The thread marker has no terminator after the key (D4, line 226), so for PR #4 the query string is a prefix of every `…squadron#42` thread. Those threads then feed D6: rule 1 (finding id, which is not PR-scoped) and rule 2 (path and line) suppress threads on PR #4 using PR #42's threads. The counts line reports them as "already on the pull request." 384's marker avoids this because it ends in ` -->` (`src/squadron/review/pr_comment.py:35`). Fix: end the query marker with a terminator, or match on the parsed key of the first line. Add a test line: "PR #4 lookup ignores PR #42 threads."

Reviewer: haiku-xhigh, run 2

### [CONCERN] `--no-tools` reviews check citations against the operator's checkout, so D3 drops findings on files the PR adds

D3 excludes findings whose `location_verified` is `False` (line 209). That flag comes from `_check_cited_paths`, which resolves the cited path under the review's cwd (`src/squadron/review/review_client.py:368-377`). With tools on, that cwd is the PR head's worktree. With `--no-tools`, `review_pr.py:507` runs the review with `checkout_cwd`. A finding that cites a file the PR adds does not resolve there, so it is marked `False`, and the post step reports `location-not-verified` and posts no thread. A cited line past the end of the checkout's older copy of a file does the same. The design does not mention this, and no test line covers `--no-tools --inline`. Fix: either run the location check against the reviewed head in the no-tools path, or drop `location_verified` from D3 and let diff membership decide, since placement already requires the path to be in the diff and the line to be added or within the margin.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Margin placement goes beyond the plan entry, and the change is not recorded

The plan entry says a finding "whose location lies on a line the PR added becomes one thread" (plan line 240), and its criterion puts the thread "on that file and line" (line 256). The margin row places a finding whose cited span is within three lines of an added line on the nearest added line, and the body names the cited location. The plan does not assign that. D1 records a plan change for the summary but not this one. The reason is real (`src/squadron/review/rounds/changed_lines.py:17-19`: reviewers often cite a neighbouring line), so the rule may be right, but it must be recorded as a plan change. The lighter option is added lines only, which is what the plan describes.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Review POST failure modes are not enumerated beyond 422 and timeout

The D9 table covers the review POST only for a 422 and a timeout. An unreachable host, a 5xx, a 403 secondary rate limit, lost authentication, and any other `CodeHostError` fall under no row. The architecture requires each failure to be named, logged at WARNING or above, and to exit non-zero (arch lines 137–141). Fix: add one row, "any other `CodeHostError` on the review POST → one write (the summary), exit 1, logged once," and give it a test.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Overweight: restated sections and an unneeded truncation

Cut candidates, named:
- `MAX_THREAD_BODY_CHARS` truncation (line 331; test lines 484–487). GitHub's comment limit is 65,536 characters, and a single finding's description is model output of ordinary length. No case in the design reaches it. Drop it and its test line.
- Risk Assessment (lines 493–504) restates D3, D6 and D9. Replace it with a pointer.
- Data Flow (lines 145–161) repeats D9's write order and D11's output. Keep the diagram; cut the rest.
- The D9 table is repeated in the success criteria (line 404) and the Test Cases. Keep one.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Outdated threads match only by finding id, and the id includes text the design says changes between runs

D5 hashes the path, the category and the title. D6 says an outdated thread matches only by id (lines 259–260), and it rejects category matching because "reviewers re-categorize the same problem between runs" (line 261). The id contradicts that rejection: a re-categorized finding gets a new id. The design also says the same problem "often" comes back with different wording (line 251), so a reworded title gets a new id too. The result is that once a thread is outdated, which happens after an edit near its line, the same finding is posted again on the next push. The Risk section (lines 496–497) does not cover this. Fix: match outdated threads on path plus normalized title, or drop category from the id and state the duplicate behavior as a known risk.

Reviewer: haiku-xhigh, run 2

### [NOTE] The placement rule for `location_verified` differs from the gate it cites

Description: D3 excludes only `location_verified is False`. The gate it relies on treats anything not `True` as unverified (gating_scope.py:109). `None` is produced when a line citation's count could not be taken (parsers.py:492-503). Use `is not True` so placement and gating agree, and add that case to Test Cases.

Reviewer: haiku-xhigh, run 1

### [NOTE] D5 includes category in the finding id, but D6 rejects category matching

Description: D6 rejects category matching because "reviewers re-categorize the same problem between runs" (lines 260-261). The id D5 hashes includes the category, and rule 1 and the outdated-thread match depend on that id. Those matches therefore fire only when category and wording are unchanged. Drop category from the id, or state that rule 1 is effectively exact-wording. Rule 2's "same path" should also say whether it means equality or `paths_match`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The model's finding has `summary`, not `title`

Description: `finding_id(path, category, title)` and the body example's "Title of the finding" (line 321) name a field `StructuredFinding` does not have. It has `summary` (review/models.py:82). Interfaces Required (lines 101-102) already uses `summary`. Use `summary` throughout.

Reviewer: haiku-xhigh, run 1

### [NOTE] The shared severity order and marker neutralization are private to `pr_comment.py`

Description: D10 says the severity order is "shared with `pr_comment.py`, defined once," and D4 relies on the zero-width break that 384 applies. But `_SEVERITY_ORDER` (pr_comment.py:25) and `_neutralize_marker` (pr_comment.py:115-122) are private. Name a module both can import, and reuse `_neutralize_marker` rather than copying it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Docstring counts will go stale

Description: protocol.py:3 says "Eleven operations," and errors.py:3 says "Twenty classes across the design's fifteen error-table rows." Both are wrong after two operations and two errors are added. The Included list should name these docstrings.

Reviewer: haiku-xhigh, run 1

### [NOTE] The dependencies frontmatter omits 917

Description: Prerequisites (line 91) lists "904 / 917, shipped," and `location_verified`, which the design uses, comes from 917 (review/models.py:106). The frontmatter lists 381, 384, 904, and 954 only. Add 917.

Reviewer: haiku-xhigh, run 1

### [NOTE] "384's three post test files" is two

Description: Only `tests/cli/test_review_pr_post.py` and `tests/cli/test_review_pr_post_failures.py` exercise `--post`. The claim that the move's proof is "384's three post test files" should name the two, unless a third exists elsewhere. The move is still checkable with those two: their patch targets (`_run_review_command`, `save_review_result`) stay in `review_pr.py`.

Reviewer: haiku-xhigh, run 1

### [NOTE] `compute_changed_lines` needs a named opt-in form, and the default must stay

Description: "A way for `compute_changed_lines` to leave deletion-only hunks out" names no parameter or return shape. The parser returns a pure deletion as `(c, c+1)` (changed_lines.py:84), and both 954's tests (tests/review/rounds/test_changed_lines.py:53-54) and its gating rely on that. The new form must be opt-in, and the design should name it. The type of `plan_threads`' `added_lines` (line 122) is also unnamed.

Reviewer: haiku-xhigh, run 1

### [NOTE] The result of `parse_thread_marker` on a non-squadron body is unspecified

Description: 388 and external tools will call `parse_thread_marker`. The design does not say whether a body with no valid marker returns None or raises. Name it, and add a test that a real non-squadron thread body yields that result.

Reviewer: haiku-xhigh, run 1

### [NOTE] The host-call timeout NFR is not restated with its value

Description: The architecture requires every host call bounded by a timeout constant (380-arch lines 141-143). The design says "its existing timeout" without the value. Restate it: 30 seconds, `HOST_COMMAND_TIMEOUT_SECONDS` (github_cli.py:76).

Reviewer: haiku-xhigh, run 1

### [NOTE] The two review-thread listings share a query but not a loop

Description: `list_unresolved_discussions` warns and returns a short list (github_cli.py:399-436), and the new listing raises. "Shares one paged query" should say whether the paging loop is factored with a truncation policy. Otherwise two copies will drift.

Reviewer: haiku-xhigh, run 1

### [PASS] The adapter additions follow the protocol rules

Description: The two operations go on the protocol (protocol.py) and on the GitHub class through `_run_gh` with its timeout (github_cli.py:537-553). Bodies travel over stdin, failures are typed and logged once through `_log_and_raise`, and FakeProcessRunner's `-X POST` marker counts the review write (tests/codehost/fake_runner.py:19-23). No review logic enters the adapter.

Reviewer: haiku-xhigh, run 1

### [PASS] Reads precede writes, and the summary-first order matches the current post step

Description: The data flow matches `_post_review` (review_pr.py:231-305): identity, discovery, live head, then writes. The post step runs after the save and does not depend on it (review_pr.py:535-539). Moving it to `review_pr_post.py` keeps 384's patch targets valid.

Reviewer: haiku-xhigh, run 1

### [NOTE] Migration plan: wrong test count, and the claimed proof is off

There are two 384 post test files (`tests/cli/test_review_pr_post.py`, `tests/cli/test_review_pr_post_failures.py`), not three. Neither imports from `review_pr`. They drive the command through `app` and patch `review_pr._run_review_command`, `save_review_result` and `pr.build_github_host`, which all stay in place. They need no import changes, and they exercise the moved code through the CLI. Fix the sentence: the two files pass unchanged.

Reviewer: haiku-xhigh, run 2

### [NOTE] Test Cases: an example scenario that git cannot produce

"Cited path `foo.py` when the diff has `a/foo.py` and `b/foo.py`" describes prefixed paths that `--name-only` and the hunk headers never print (`changed_lines.py:32`). Use `src/foo.py` and `lib/foo.py`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Threads stack across pushes; record the outcome

Each post at a new sha opens threads for findings with no match. Threads for findings that have since been fixed stay open until a person resolves them, since squadron never does (lines 75–76). The architecture's "updates or supersedes rather than stacking" (arch line 193) is about the comment, and this slice follows the thread model the plan sets. That is a reasonable outcome, but Risks should say it, because walkthrough step 5 depends on it.

Reviewer: haiku-xhigh, run 2

### [NOTE] `location_verified` of `None` is accepted; 954's gating rule requires `True`

`src/squadron/review/rounds/gating_scope.py:109` treats anything other than `True` as unverified. D3 excludes only `False`. `None` means "not checked," which the field documentation calls the common case (`src/squadron/review/models.py:107-109`). The design should say why an unchecked location may place a thread, or follow 954. This ties to the `--no-tools` finding above.

Reviewer: haiku-xhigh, run 2

### [NOTE] Under-specified seams

- `compute_changed_lines` needs an opt-in added-lines form. The default must keep today's `(50, 51)` for a pure deletion, which `tests/review/rounds/test_changed_lines.py:53-54` pins. Say it is a parameter that defaults to current behavior.
- `_post_review` (`review_pr.py:231-238`) must receive the fetched range and the checkout to call `compute_changed_lines`. The signature change is not stated, and `_post_threads(...)` takes unspecified arguments.
- `MAX_THREAD_BODY_CHARS` has no value, if it is kept.

Reviewer: haiku-xhigh, run 2

### [NOTE] `finding.title` is named `summary` in the code

D5 and D10 say "title." The `StructuredFinding` field is `summary` (`src/squadron/review/models.py:82`), which the Interfaces section gets right (line 101). Use the field name in D5 so the implementer does not add a `title` field.

Reviewer: haiku-xhigh, run 2

### [NOTE] Restate the timeout NFR with its value

The architecture requires every host call to be bounded by a timeout constant (arch lines 141–143). The design says "its existing timeout" without the value. Restate it: `HOST_COMMAND_TIMEOUT_SECONDS`, 30 (`src/squadron/codehost/github_cli.py:76`), for both new calls.

Reviewer: haiku-xhigh, run 2

### [NOTE] Post-move file sizes

After the move, `review_pr.py` stays at about 440 lines (541 minus the roughly 100-line post step), above the ~300-line guideline. `review/pr_threads.py` takes the marker, id, body, placement, already-posted rule and plan in one module. State the post-move size, and say whether placement moves to its own module.

Reviewer: haiku-xhigh, run 2

### [NOTE] The walkthrough's marker check may read someone else's comment

`gh api repos/…/pulls/<n>/comments --jq '.[0].body'` returns the first review comment on the PR, which on an active PR is often a person's. Select by prefix instead: `select(.body | startswith("<!-- squadron-finding:"))`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Concurrent double post: report the duplicate threads

The architecture says a race's extra marked comments are reported, not silently left (arch lines 294–296). D6's test line says the duplicate threads are "neither touched," with no report. Add the same one-line report used for other-login comments.

Reviewer: haiku-xhigh, run 2

### [NOTE] Squadron's own threads become prompt input on the next review

`assemble_pr_metadata` (`src/squadron/cli/commands/review_pr.py:69-73`) feeds every unresolved review thread to the model as "Unresolved discussions." The threads this slice posts, with their marker lines and "Generated by squadron" footers, therefore become prompt input on the next `sq review pr` run. The architecture's intent (open review comments, arch lines 176–180) covers this, but the design should say so and say whether marker lines are stripped first.

Reviewer: haiku-xhigh, run 2

### [PASS] Existing-code claims that hold

Verified as described: `review_pr.py` is 541 lines (line 66); `github_cli.py` is 697 lines; `compute_changed_lines`, `parse_hunk_headers` and `CHANGED_LINES_MARGIN = 3` exist; `location_path`, `location_span` and `paths_match` exist; `PullRequestRecord.head_sha`, `FetchedRange.diff_range` and `ReviewResult.structured_findings` have the named fields; `FakeProcessRunner.write_calls` counts `("-X", "POST")`; the 384 adapter operations exist. `head_resolution` returns the API head, so `record.head_sha` is the sha the fetched range reflects.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 31325 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 86
- Tokens — prompt / cached / cache write / completion / reasoning: 3530814 / 3153435 / 377317 / 259706 / not computed
- Duration: 1170.5 s
- Cost: $0.95
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

- Finding 1: fixed. D7 carries the host's `errors[]` with its message; D9's hint now says a pending review must be submitted or discarded on the host and a refused line needs a post without `--inline`.
- Finding 2: fixed. D9 says the post step logs the `compute_changed_lines` failure at WARNING.
- Finding 3: fixed. One rule, "first comment starts with the marker", in D4, D7 and the docs; test line added.
- Finding 4: fixed. New D12: with `--inline` the summary ends with a hidden `squadron-reviewed` line carrying the reviewed sha, which 388 reads through `find_marked_comments`. 384's marker is unchanged. Plan entry edited.
- Finding 5: fixed. Test lines added for `pass`, `path#symbol` and no/`unverified` location; the `a/`/`b/` example replaced.
- Finding 6: fixed. Architecture edited: the "exactly two" sentence, the operation list, and Anticipated Slices (387, 388). D1's edit list names them.
- Finding 7: fixed. Body-length cut and the 50-thread cap removed, with their reason, test lines and the severity sort.
- Finding 8: fixed. D8: `commit_sha` and both markers' `sha=` are `fetched.head_sha`; criterion updated.
- Finding 9: fixed. `pr_threads.py` takes the PR key and sha as strings and imports nothing from the adapter package; the boundary test is unchanged.
- Finding 10: fixed. Criterion restated in D6's terms; walkthrough step 4, the live-run criterion and the overview agree; the "re-run posts only the threads" sentence is gone.
- Finding 11: fixed. Walkthrough step 3 selects by marker prefix.
- Finding 12: fixed. New D13: `assemble_pr_metadata` skips threads starting with squadron's thread marker; test line added.
- Finding 13: rejected as intended. `paths_match` is the one rule for whether two paths name the same file, and 954's `gating_scope.py` already imports it from that module; Interfaces Required says so. Moving it is outside this slice.
- Finding 14: fixed. `thread_marker_query` ends with the space after the key and matching is anchored at the start; test line for #4 against #42 added.
- Finding 15: fixed. `location_verified` dropped from D3; the diff decides. Test line for `--no-tools` on a file the PR adds.
- Finding 16: fixed. Margin placement kept and recorded: D3 states it goes beyond the plan, and the plan entry is edited.
- Finding 17: fixed. D9 row added for any other failure of the review post.
- Finding 18: fixed. Truncation cut; Risk Assessment reduced to two risks pointing at D3, D6 and D9; the paragraph under the Data Flow diagram and the duplicate truncation test line removed.
- Finding 19: fixed. Category dropped from the finding id (D5); the outdated-and-reworded duplicate is stated in D6 and Risks.
- Finding 20: resolved by 15; the `location_verified` row is gone.
- Finding 21: resolved by 19; the id no longer includes category.
- Finding 22: fixed. `summary` used throughout.
- Finding 23: no change (note). The severity-order sentence was removed with the cap.
- Finding 24: no change (note).
- Finding 25: resolved by 15; 917 is no longer a prerequisite.
- Finding 26: fixed. Two files, named, passing unchanged.
- Finding 27: no change (note).
- Finding 28: no change (note).
- Finding 29: no change (note).
- Finding 30: no change (note).
- Finding 31: no change (pass).
- Finding 32: no change (pass).
- Finding 33: fixed with 26.
- Finding 34: fixed with 5.
- Finding 35: no change (note).
- Finding 36: resolved by 15.
- Finding 37: no change (note); `MAX_THREAD_BODY_CHARS` is removed.
- Finding 38: fixed with 22.
- Finding 39: no change (note).
- Finding 40: no change (note).
- Finding 41: fixed with 11.
- Finding 42: no change (note).
- Finding 43: resolved by 12.
- Finding 44: no change (pass).
