---
docType: review
layer: project
reviewType: tasks
slice: inline-review-threads-on-the-pr
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261222
dateUpdated: 20261222
reviewedSha: fd4395840de5646aceb3db37068d4c87d9fc7b2e
reviewedBlob: 93d1beb0d379a8fa9c1eaf29c79ad76d66693059
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md"
    chars: 14913
    sha256: fed687791e8f346ee4681a14bb2baae3a3e8b87199ea18f279bd3ee50c2e26e4
    whole: true
  - key: against
    path: "project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md"
    chars: 41123
    sha256: 702a117bdb1f3f26d21a8ba16cf72b70993a1a5d46f29b830b6a817113a4e964
    whole: true
filesRead:
  - "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-1.md"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/review/pr_comment.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "src/squadron/review/save_target.py"
  - "src/squadron/codehost/models.py"
  - "tests/cli/conftest.py"
  - "tests/cli/test_command_surface.py"
  - "project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - "tests/cli/test_review_pr.py"
  - "src/squadron/codehost/github_parse.py"
  - "tests/cli/test_review_pr_post.py"
  - "src/squadron/codehost/github_cli.py"
  - "tests/review/test_models.py"
  - "src/squadron/codehost/github_queries.py"
  - "tests/codehost/test_import_boundaries.py"
  - "CHANGELOG.md"
  - "tests/cli/test_review_pr_persistence.py"
  - "commands/sq/review.md"
  - "docs/COMMANDS.md"
searches:
  - "grep def post_review|def compose_summary|def compose_comment|def assemble_pr_metadata|def _exit_on|def review_pr\\b|def resolve_and_fetch_pull_request|def resolve_repo_cwd|def render_code_host_error|HOST_COMMENT_MAX_CHARS|THREAD_MARKER_PREFIX|def verdict_from|def compute_changed_lines|class FetchedRange|c\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep class Severity|class StructuredFinding|class ReviewFinding|class Verdict\\b|class Verdict\\(|structured_findings|StrEnum|reviewed_sha|\"pr\"|targetKind|\"model\"|\"verdict\" in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "list_files {tests/cli/test_command_surface.py,tests/cli/test_review_pr_post.py,tests/cli/test_review_pr_post_failures.py,tests/cli/test_review_pr_persistence.py,tests/cli/test_review_pr.py,tests/cli/test_review_save.py,tests/review/test_models.py,tests/review/test_pr_markers_doc.py,tests/review/test_saved_pr_r\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep def key|def head_sha|class PullRequestRecord|def resolve_and_fetch_pull_request|def resolve_reviewed_sha|def pr_review_repo|def _run_gh|def write_calls|def render_code_host_error in /Users/manta/source/repos/manta/squadron"
  - "grep ^def |^class |patch\\(|^from |^import |_run_gh|monkeypatch\\.setattr in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_post.py"
  - "grep ^def |^class |patch\\(|^from |^import |monkeypatch\\.setattr|_post_review|_resolve_live_head in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_post_failures.py"
  - "grep host writes|exactly two|two writes|summary comment|review carries only|squadron-reviewed|squadron-finding|--inline in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep ## Subcommand: pr|--post|--dry-run|Unreleased|review pr in /Users/manta/source/repos/manta/squadron"
  - "grep pydantic in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep exactly two|host writes|Anticipated|posting paragraph|operation list in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - "grep def find_marked_comments|def list_unresolved_discussions|def to_discussions|bodyText|bodyHTML|\"body\"|startswith|in comment\\.body|marker in in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep structured_findings|\\.json\"\\)|json\\.loads|read_text\\(\\)\\) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 387|two writes|writes|posting paragraph|PR-base|PR base in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - "grep \"structured_findings\"|'structured_findings'|keys\\(\\) ==|== \\{\"|targetKind|\"reviewed_sha\"|rulesSource in /Users/manta/source/repos/manta/squadron"
  - "grep def assemble_pr_metadata|assemble_pr_metadata|Unresolved discussions|list_unresolved_discussions|class .*Host|def list_unresolved in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr.py"
  - "grep REVIEW_THREADS_QUERY|comments\\(first|reviewThreads\\( in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_queries.py"
  - "grep reviewedSha|reviewed_sha in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep \\[Unreleased\\]|^### Added in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep json\\.loads?\\(|json\\.load\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep structured_findings|to_dict\\(|targetKind|reviewed_sha|\\[\"slice\"\\]|\"pr\" not in|not in data in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def verdict_from_|def compose_|HOST_COMMENT_MAX_CHARS|def compute_changed_lines|def paths_match|def location_path|def location_span|def render_code_host_error|def assemble_pr_metadata|def save_review_result|def frontmatter_fields|def reviewed_sha|def write_calls|class FetchedRange|class PullRequestR\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep def to_dict|class StructuredFinding|class ReviewResult|class ReviewFinding|description|structured_findings|total_findings in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep class UnresolvedDiscussion|def list_unresolved_discussions|REVIEW_THREADS_QUERY|bodyText|bodyHTML|def to_discussions|MAX_DISCUSSION_PAGES in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class ReviewDiscussion|class ReviewComment|class MarkedComment|class OperatorIdentity|class Operator|def identify_operator in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep Unresolved discussions|def pr_review_repo|def _run_review_command|_run_review_command|assemble_pr_metadata in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/cli/test_review_pr*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/{review,cli,codehost}/**/test_{models,review_save,pr_markers_doc,saved_pr_review,import_boundaries,command_surface}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep ## Subcommand: pr|## Subcommand: |--post|--dry-run|--json in /Users/manta/source/repos/manta/squadron/commands/sq/review.md"
  - "grep ^## \\[Unreleased\\]|^### Added|^## \\[ in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep sq review pr|review pr in /Users/manta/source/repos/manta/squadron"
  - "grep structured_findings|to_dict\\(\\)|set\\(.*keys|\"template_name\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^from pydantic|^import pydantic|BaseModel in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep \"structured_findings\"|structured_findings in /Users/manta/source/repos/manta/squadron/tests"
  - "grep pydantic in /Users/manta/source/repos/manta/squadron"
  - "grep as_json=True|json.loads\\(|== \\{\\s*$|set\\(data\\)|set\\(payload\\)|set\\(parsed\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep as_json|\\.json|json\\.loads|reviewed_sha|targetKind|rulesSource in /Users/manta/source/repos/manta/squadron/tests/review/test_save_target.py"
  - "grep as_json=True|json\\.loads|\\.json\"|keys\\(\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"--json\"|use_json=True|as_json=True in /Users/manta/source/repos/manta/squadron/tests"
  - "grep target=|SliceTarget\\(|ArchTarget\\(|StepTarget\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep json|as_json|--json|keys|reviewed_sha|\\\"pr\\\" in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_persistence.py"
  - "grep \\.json|as_json|json\\.loads in /Users/manta/source/repos/manta/squadron/tests/review/test_models.py"
  - "grep def resolve_and_fetch_pull_request|def _exit_on|def write_calls|class FakeProcessRunner|def resolve_reviewed_sha|def resolve_pull_request in /Users/manta/source/repos/manta/squadron"
  - "grep Facts checked|fixtures/gh|reviewthreads|README in /Users/manta/source/repos/manta/squadron/tests/codehost/fixtures/gh"
  - "grep pydantic|file boundar|boundar in /Users/manta/source/repos/manta/squadron/project-documents/ai-project-guide/project-guides/rules/python.md"
  - "grep json\\.loads|structured_findings|set\\(.*keys|== \\{|as_json|\"--json\" in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr.py"
turns: 93
promptTokens: 4226970
cachedTokens: 3854001
cacheWriteTokens: 372897
completionTokens: 254046
durationSeconds: 1011.0
costUsd: 0.934839
runId: run-20261222-p5-893080b4
squadronVersion: 0.25.18
findings:
  - id: F001
    severity: concern
    category: sizing
    summary: "Task 13 is one commit covering the slice's core"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:29-85"
  - id: F002
    severity: concern
    category: data-integrity
    summary: "The composed summary body has no length test, and the budget ignores the joining newlines"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:47-49"
  - id: F003
    severity: concern
    category: coverage
    summary: "The `commit_id` criterion is tested for one case only"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:61-63"
  - id: F004
    severity: concern
    category: coverage
    summary: "No CLI test covers posting after a push or a partial match, and Task 20 claims one exists"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:231-232"
  - id: F005
    severity: concern
    category: scope
    summary: "Task 15 widens the JSON change to every targeted save, beyond the design"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:103-109"
  - id: F006
    severity: concern
    category: error-handling
    summary: "`SavedReviewError` and schema errors are not rendered, so a bad file becomes a traceback"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:126-128"
  - id: F007
    severity: concern
    category: coverage
    summary: "13.3 assertions missing: no list when there is none, reasons not printed, reviewed marker not found by query"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:64-66"
  - id: F008
    severity: concern
    category: testability
    summary: "13.3 relies on 384's helpers, which are private to 384's test file"
    location: "tests/cli/test_review_pr_post.py:156"
  - id: F009
    severity: concern
    category: spec-ambiguity
    summary: "The JSON key is named two ways"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:103-104"
  - id: F010
    severity: concern
    category: correctness
    summary: "The loader passes lower-case severities to a rule that takes `Severity`"
    location: "src/squadron/review/models.py:568"
  - id: F011
    severity: concern
    category: dry
    summary: "The loader copies the PR key format that `PullRequestRecord.key` defines"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:123-125"
  - id: F012
    severity: concern
    category: docs
    summary: "18.1 states one match rule for all four markers, and two do not follow it"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:183-186"
  - id: F013
    severity: concern
    category: design-consistency
    summary: "Hidden-list ids cannot be passed to `--drop`"
    location: "src/squadron/review/models.py:567"
  - id: F014
    severity: concern
    category: error-handling
    summary: "`--from` silently ignores the options that shape a review's output and save"
    location: "src/squadron/cli/commands/review_pr.py:334"
  - id: F015
    severity: concern
    category: sequencing
    summary: "The branch point for `--from` is not named, and the natural placement runs the steps the task forbids"
    location: "src/squadron/cli/commands/review_pr.py:374"
  - id: F016
    severity: concern
    category: coverage
    summary: "D9's failure table is only partly asserted"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:76"
  - id: F017
    severity: concern
    category: sequencing
    summary: "A plain `--post` after `--inline` erases the hidden list and reviewed marker, and Task 20 reads the list after doing that"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:225"
  - id: F018
    severity: concern
    category: consistency
    summary: "Step 8 names no PR and conflicts with the one-scratch-PR Precondition"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:227"
  - id: F019
    severity: note
    category: sizing
    summary: "Task 14 is smaller than a task"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:87-97"
  - id: F020
    severity: note
    category: testability
    summary: "A pre-slice fixture cannot come from `save_review_result` with a PR target"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:138"
  - id: F021
    severity: note
    category: spec-gap
    summary: "Where `--from` branches off, and which options it silently ignores, are unspecified"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:154-161"
  - id: F022
    severity: note
    category: edge-case
    summary: "A drop replaces a saved UNKNOWN or stated verdict"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:130-132"
  - id: F023
    severity: note
    category: sequencing
    summary: "The reviewed marker lands before the thread post, and the review body needs write 1's URL"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:47-52"
  - id: F024
    severity: pass
    category: sequencing
    summary: "13.1's refusal sits beside the existing `--dry-run` check"
    location: "src/squadron/cli/commands/review_pr.py:361-367"
  - id: F025
    severity: pass
    category: coverage
    summary: "14.1's filter sees the marker the discussions carry"
    location: "src/squadron/codehost/github_parse.py:128-144"
  - id: F026
    severity: pass
    category: docs
    summary: "18.3's claim that D1's architecture edits are already in"
    location: "project-documents/user/architecture/380-arch.pull-request-workflow.md:69-74"
  - id: F027
    severity: note
    category: notes
    summary: "Task 19's import-boundary bullet repeats an existing test"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:209"
  - id: F028
    severity: note
    category: notes
    summary: "CHANGELOG has no `### Added` under `[Unreleased]`, and Task 18's commit type does not match its test"
    location: "CHANGELOG.md:16"
  - id: F029
    severity: note
    category: notes
    summary: "The severity conversion for `drop_findings` is not named"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:129"
  - id: F030
    severity: note
    category: coverage
    summary: "Two rules have no test"
    location: "project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:94"
---

# Review: tasks — slice 387

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $0.4954 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 16 findings | $0.4364 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 24 → 18 findings | $0.0031 |

## Findings

### [CONCERN] Task 13 is one commit covering the slice's core

13.2 (effort 4, lines 37-57) carries the reads, the split, the summary body, the dry run, both writes, the counts, and the whole D9 table. 13.3 adds ten test bullets across two new files, and the task ends in one commit. It is the largest task in either file. Split 13.2 into (a) summary, reviewed marker, dry run and counts, and (b) the thread write and the D9 failure rows. Each gets its tests and a commit at a working point.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 13 is too large for one task and one commit" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:37)

13.2 (37-57) is effort 4 with eight bullets: reads, the thread split, the summary body and budget, the dry run, both writes, the reviewed marker, the counts, and D9's failure table. 13.3 adds about eleven test bullets across two new files, and 13.1-13.3 all land in the one commit at line 85. The read-only path (reads, plan, dry run) is testable on its own. Split 13.2 there: first reads, plan and dry run with their tests; then the two writes, reviewed marker, D9 failures and counts with theirs.

### [CONCERN] The composed summary body has no length test, and the budget ignores the joining newlines

13.2 says the unthreaded block gets "the budget left under `HOST_COMMENT_MAX_CHARS` after the visible text and the reviewed marker", and that the three parts are newline-joined. The task does not subtract the two joining newlines, so an off-by-two budget gets the whole summary rejected at the host limit. The design's case at lines 724-725 needs the composed body under the limit, fails first, `omitted=` present, and the visible list whole. Part 1 6.2 tests the block alone with a budget. No 13.3 bullet checks the composed body. Add a CLI test that asserts `len(body) <= HOST_COMMENT_MAX_CHARS` and a complete visible list, and state the newline accounting.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The composed summary's size budget is tested only in pieces" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:47)

Line 48 computes the budget left under `HOST_COMMENT_MAX_CHARS` after the visible text and reviewed marker. Part 1 6.2 tests `unthreaded_block` against a budget it is handed. Nothing tests the posted body as a whole. Design 724-725 requires the body under the limit, fails first, `omitted=` correct, and the visible list whole. An off-by-one in the arithmetic passes every listed test. Add a CLI test in 13.3 that overflows the limit and asserts the stdin length and that every visible finding line is present.

### [CONCERN] The `commit_id` criterion is tested for one case only

Design lines 576-578 require `commit_id == fetched.head_sha` when the operator is the PR author, when the live head differs, and when `record.head_sha` differs. 13.3 asserts only the default run. Part 1's Facts say `fetched.head_sha` always equals `record.head_sha` today, so the third case needs a fixture that makes them differ. The task should say how to build it, or the criterion should carry a D8 note that the case cannot arise yet. Add the author and live-head cases as bullets.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The payload's three conditions in the success criteria have no test" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:61)

Design 576-578 requires the payload's `commit_id` to equal `fetched.head_sha` "including when the operator is the PR author, when the live head differs, and when `record.head_sha` differs." Lines 61-63 assert only the plain case. The live-head case is reachable: `_resolve_live_head` is a separate host read (`review_pr.py:280`) and can return a different head. Add CLI tests for a differing live head and for the operator as author. Part 1's Facts (lines 57-61) say the record-vs-fetched case cannot occur today. The task should say so rather than leave that clause open.

### [CONCERN] No CLI test covers posting after a push or a partial match, and Task 20 claims one exists

Design lines 567-571 require, at command level, that a run where some findings match posts a review holding only the unmatched ones, and that an open thread whose host-reported line moved within the margin suppresses its finding. 13.3's existing-thread bullets (68-71) use one finding and no moved line. Task 20 step 5 is dropped with the note "CLI tests (Task 13) cover posting after a push." That is false. Part 1 5.3 tests the matching rule at unit level, so a CLI test with a fake host whose thread has a moved `line` would close the gap. Then the note can be corrected.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Post-after-push criterion has no test, and the walkthrough's reason for skipping step 5 is false" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:231)

Line 231 says "CLI tests (Task 13) cover posting after a push." The list at 58-83 has no case where an open operator thread's host-reported `line` has moved. The existing-thread cases (68-71) reuse the same finding id. Design 570-571 (an open thread within the margin gets no new thread for its finding) therefore has no test at any level this file names. Part 1 5.3 (lines 214-218) covers resolved-within-margin, not open-within-margin. Skipping the live step 5 is consistent with the Precondition (Part 1 67-70: no task pushes), so the skip stands. The false statement and the missing test do not. Add the open-thread-moved case to 5.3 or 13.3, and correct line 231.

### [CONCERN] Task 15 widens the JSON change to every targeted save, beyond the design

Lines 107-109 say "Decided: the target's fields go into every targeted JSON save, not only PR saves." The design says the opposite. D14 (design lines 447-449) says "the JSON saved for a PR review gains three things." No success criterion needs slice, arch or step JSON to change. The effect: the JSON branch (`src/squadron/review/persistence.py:1087-1089`) would add `slice`, `targetKind` and `rulesSource` to every slice, arch and step JSON. It would also add `reviewed_sha`, which calls `resolve_reviewed_sha`, a git call, through `SliceTarget.reviewed_sha` (`src/squadron/review/save_target.py:159-160`). A JSON-only save that makes no git call today would make one, and logs a WARNING when git cannot answer (`persistence.py:224`). No reader in `review/`, `pipeline/actions/` or `cli/commands/review*.py` loads saved review JSON, so nothing in the repo breaks. The change is still outside the slice's stated scope. Limit the additions to PR targets, or record the reversal of D14 with its reason.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 15.1 widens the saved-JSON change to every targeted save, beyond the design" (project-documents/user/tasks/387-tasks.inline-review-threads-on-the-pr-2.md:107)

Lines 103-109 make the JSON branch of `save_review_result` add `reviewed_sha` and `frontmatter_fields()` for every target, and mark that "Decided." The design limits the change to PR reviews: "The JSON saved for a PR review gains `pr`, `reviewed_sha`, and `description`" (design 447-449; Included at 77-79). Today the JSON branch ignores the target (`persistence.py:1087-1089`). As written, every `--json` slice, arch and step save gains `slice`, `targetKind`, `rulesSource` and `reviewed_sha`. For those targets `reviewed_sha()` runs `resolve_reviewed_sha(cwd)`, a git call on a path that makes none today (`save_target.py:159-160`, `213-214`, `265-266`). The "write one line if a consumer breaks" hedge names no consumer. Limit the new keys to PR targets, or record the wider contract in the design before 15.1.

### [CONCERN] `SavedReviewError` and schema errors are not rendered, so a bad file becomes a traceback

16.1 raises `SavedReviewError` for a missing file, invalid JSON, missing keys, and (in `drop_findings`, lines 129-130) an unknown `--drop` id. Nothing in 17.2 says the CLI catches it. `review_pr` catches only `CodeHostError` (`src/squadron/cli/commands/review_pr.py:380-382`), and `render_code_host_error` takes only that type. Uncaught, the error becomes a traceback with exit 1. 17.3 checks only "exits 1 with zero writes" for the bad-file row, and a traceback passes that. A Pydantic schema error for a wrong type, such as `number` as a string, is not converted at all. The task should say: catch `SavedReviewError` and the Pydantic error in the `--from` flow, print the message, exit 1. Then assert the message in 17.3, since design line 711 requires the missing keys to be named at CLI level.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`SavedReviewError` has no named catch site" (src/squadron/cli/commands/review_pr.py:380)

Task 16.1 (lines 126-129) raises `SavedReviewError` for a missing or non-JSON file, missing keys, and an unknown `--drop` id. Task 17.2 does not say who catches it. `review_pr` catches only `CodeHostError` (380-382). Uncaught, the operator gets a traceback instead of the named message and exit 1 that the design requires (design 457-466). Name the handler in 17.2: catch around the load and drop, print the message, exit 1.

### [CONCERN] 13.3 assertions missing: no list when there is none, reasons not printed, reviewed marker not found by query

Three success criteria have no assertion. Design lines 595-597 require "with no such finding the body has no list"; 13.3 never checks that. Design lines 564-566 require the reasons to be printed; 64-66 asserts only that the counts line is printed. Design lines 613-615 require 388 to find the reviewed marker through `find_marked_comments`; no test queries the summary that way. Add these as assertions to the bullets at 64-66 and 72-73.

Reviewer: haiku-xhigh, run 1

### [CONCERN] 13.3 relies on 384's helpers, which are private to 384's test file

13.3 says "reusing `pr_review_repo` and 384's script helpers." `pr_review_repo` is shared (`tests/cli/conftest.py:83`). The rest is module-private to `tests/cli/test_review_pr_post.py`: `_hermetic_pr_repo` (autouse, 53-54), `_resolve_script` (75), `patched_host` (156), `fake_result` (173), `_runner_of` (204), and others. Sharing them means moving them into a support module, as `tests/cli/pr_create_support.py` does. That changes 384's two files, which conflicts with "pass unchanged" unless the rule means behavior only. Copying them breaks the no-duplicate-logic rule. The task must choose one. New test modules must also request `pr_review_repo` explicitly, or they read whatever refs the checkout carries, which the fixture's docstring warns against.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The JSON key is named two ways

Line 104 asks for the target's fields "under the same keys as the markdown has them", and line 103 names the key `reviewed_sha`. The markdown writes `reviewedSha:` (`src/squadron/review/persistence.py:568`), and 15.2 (line 112) and 16.1 (line 123) use `reviewed_sha`. An implementer following "same keys as the markdown" would write `reviewedSha` and fail 15.2 and the 16.1 parse. Name the JSON key `reviewed_sha`, as D14 does, and drop "the same keys as the markdown has them" for that key.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The loader passes lower-case severities to a rule that takes `Severity`

`StructuredFinding.severity` is `f.severity.value.lower()` (`models.py:568`). `Severity` values are upper-case (`models.py:34-40`). Part 1 7.1 makes `verdict_from_severities` take `Severity` values, and 16.1 says the verdict is `verdict_from_severities` over the remaining findings (lines 130-131) without saying the file's strings must become `Severity` first. Compared as strings, `"concern" in {Severity.CONCERN}` is False, so every drop can post PASS. Task 4.1 already has a lower-case helper for placement, and 16.1 should reuse it. `PostableReview.verdict` has the same problem: `compose_comment` reads `result.verdict.value` (`pr_comment.py:48`), so a plain-string verdict fails. 17.3's verdict check would catch the first only if its fixture leaves a concern behind.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The loader copies the PR key format that `PullRequestRecord.key` defines

16.1 says the saved key is "built the way `PullRequestRecord.key` builds it." That format is `f"{host}/{owner}/{repository}#{number}"` (`src/squadron/codehost/models.py:55`). `saved_pr_review.py` may not import codehost, so the task would copy the format into a second file. The key is used in an equality check, the 17.2 refusal, so it must be defined once. Compare the saved `pr` fields with the record's `host`, `owner`, `repository` and `number`, or move one formatter to a module both can import, and name which.

Reviewer: haiku-xhigh, run 1

### [CONCERN] 18.1 states one match rule for all four markers, and two do not follow it

18.1 gives each marker's match rule as "first comment's raw `body` starts with it." 384's summary marker and the reviewed marker are found by `find_marked_comments`, which matches with `marker in body` (`src/squadron/codehost/github_cli.py:309`), not a prefix. A published contract that says "starts with" for those two documents a rule the code does not implement, and 388 would rely on it. Document each rule as it is: a prefix for the thread marker (D4), and a substring for 384's summary marker and the reviewed marker.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Hidden-list ids cannot be passed to `--drop`

The file and the visible summary use `F###` ids (`StructuredFinding.id = f"F{i:03d}"`). D14 says `--drop` takes those (design 440). D15 writes the hidden list's `id` as D5's 12-hex hash (design 493). A tool that reads an entry from the hidden list and drops it gets "unknown id" from `drop_findings` (Task 16.1, lines 129-130). The task inherits the mismatch without addressing it. Either D15's entries also carry the `F###` id, or the design says how a tool maps a hash back.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `--from` silently ignores the options that shape a review's output and save

Task 17.1 (lines 150-152) refuses six options with `--from`. `review_pr` also registers `--output` (334), `--output-path` (335), `--reviews-dir` (340), `--json` (349) and `--no-save` (350). With `--from` each is accepted and does nothing, so `--from f.json --json` writes no JSON and says nothing. D14 refuses "an option that only shapes a review run" (design 462), which by its own wording covers these. Line 151's "The six options are listed once" does not say where that list lives or whether it must include these. Add them, or state why each is harmless.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The branch point for `--from` is not named, and the natural placement runs the steps the task forbids

Task 17.2 (line 156) says to load the file and apply `--drop` before `resolve_and_fetch_pull_request`. Lines 160-161 say no review runs and `assemble_pr_metadata` is not called. The task does not say where in `review_pr` that happens. The body resolves the repo (367), enters the logging context (372), then in one `try` resolves, fetches and calls `assemble_pr_metadata` (374-379). A branch placed after that `try` performs the discussion read the task forbids. The branch must come before line 374, and the review-only steps (`assert_reviewable_scope` at 395, rules at 409, save) must be skipped.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D9's failure table is only partly asserted

Design 586 asserts every D9 row. Lines 76-79 cover `list_marked_threads` failure and truncation, `compute_changed_lines` returning None, summary-write failure, the 422, and a timeout on the review post. Not covered: the three 384 reads failing under `--inline` (D9 row 1, design 362), which now run before a fourth read; and row 5's other failures (unreachable host, 5xx, rate limit, lost auth; design 366). One parametrized test over those errors, run with `--inline`, closes both, asserting exit 1 and the write count D9 gives.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A plain `--post` after `--inline` erases the hidden list and reviewed marker, and Task 20 reads the list after doing that

Step 6 runs plain `--post` on the same PR (line 225). Without `--inline`, the summary is rebuilt by `compose_comment` (`review_pr.py:285`) and written over the old body (297-298). That body has no hidden block and no reviewed marker, which is what D12 and D15 specify (design 412-414, 514). So by Step 9 (lines 229-230), which reads the same PR's summary for the `squadron-unthreaded` line (design 670-676), the line is gone. D12 says 388 relies on the reviewed marker, and the 422 hint (design 370-372) points an operator at a plain post. Move Step 9 before Step 6, or read the list from an `--inline` run, and state in 20.1 and the design that a plain post clears both markers.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Step 8 names no PR and conflicts with the one-scratch-PR Precondition

The design runs step 8 "on a second PR with nothing posted yet" (design 657-658, 664-665). The Precondition (Part 1 lines 67-70) names one scratch PR, and this file says "Writes only to it" (line 217). Either step 8 runs on the scratch PR after Step 2, so "nothing posted yet" is false and the count-line check runs against a summary that already has threads, or it needs a second PR the Precondition does not provide. Pick one and write it into the task and the Precondition.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 14 is smaller than a task

It is one filter line and one test, in its own commit. Both it and Task 13 edit `review_pr.py`'s prompt path, so folding it into Task 13 or Task 15 would be reasonable. Keep it separate only if its own commit is wanted.

Reviewer: haiku-xhigh, run 1

### [NOTE] A pre-slice fixture cannot come from `save_review_result` with a PR target

Saving with a PR target always writes `pr` and `reviewed_sha`. Saving with no target and no slice info raises `ValueError` (`src/squadron/review/persistence.py:1079-1081`). A file without `pr` or `reviewed_sha` can come from a `slice_info` save with no target. 16.2 should say so, because "fixtures written by `save_review_result` itself, not by hand" has no other way to produce it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Where `--from` branches off, and which options it silently ignores, are unspecified

17.2 does not say where `review_pr` hands off to `review_pr_from.py`. The hand-off must come before `assemble_pr_metadata` (`review_pr.py:379`), or `--from` fetches discussions. 17.2 says `assemble_pr_metadata` must not be called, but no 17.3 bullet checks it. Options outside the six refused (`--json`, `--output`, `--output-path`, `--reviews-dir`, `--no-save`, `-v`) are silently ignored under `--from`. The design lists only six, so this is a note.

Reviewer: haiku-xhigh, run 1

### [NOTE] A drop replaces a saved UNKNOWN or stated verdict

After a drop, the verdict is recomputed from the remaining severities. A saved `UNKNOWN` (a parse failure) becomes PASS when no concern remains. So does a stated verdict above the findings' floor (`src/squadron/review/parsers.py:160-161`, #408). D14 decides this, and the task follows it. The task should say that the replacement happens, so a reader of the summary is not misled into thinking a judge made the verdict.

Reviewer: haiku-xhigh, run 1

### [NOTE] The reviewed marker lands before the thread post, and the review body needs write 1's URL

Write 1 (the summary with the reviewed marker) lands before write 2 (the threads). If write 2 fails or the process is killed between them, the head carries the reviewed marker with no threads. Re-running `--post --inline` completes it, because D6 finds no match and posts the threads. But 388 reads the marker as "reviewed" and will not re-run. D9 accepts this, so it is not a defect. The review body links the summary URL, so it can be built only after write 1 returns; the task does not say so, and a junior could build it first.

Reviewer: haiku-xhigh, run 1

### [PASS] 13.1's refusal sits beside the existing `--dry-run` check

The `--dry-run requires --post` check is at line 361 and `resolve_repo_cwd` at 367. The task's "beside the existing `--dry-run` check, before `resolve_repo_cwd`" matches.

Reviewer: haiku-xhigh, run 1

### [PASS] 14.1's filter sees the marker the discussions carry

`REVIEW_THREADS_QUERY` uses `comments(first:1)` (`src/squadron/codehost/github_queries.py:45`), so `to_discussions` yields one entry per thread, carrying the first comment's raw `body`. A prefix check on `ReviewDiscussion.body` sees the marker, and replies cannot leak in.

Reviewer: haiku-xhigh, run 1

### [PASS] 18.3's claim that D1's architecture edits are already in

The architecture carries the line-thread paragraph (69-74), and the PR-base sentence now says `sq pr create` adds one host write and that 387 added the review (331-332). The slice plan carries the 387 edits (`project-documents/user/architecture/380-slices.pull-request-workflow.md:239-256`). Task 18.3's "D1 edits are in already" holds.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 19's import-boundary bullet repeats an existing test

`tests/codehost/test_import_boundaries.py::test_review_does_not_import_codehost` already covers every `review/*.py`. The bullet is harmless; keep it or drop it.

Reviewer: haiku-xhigh, run 2

### [NOTE] CHANGELOG has no `### Added` under `[Unreleased]`, and Task 18's commit type does not match its test

`[Unreleased]` has `### Changed` and `### Fixed` only. Task 18.4 (line 201) says "→ `### Added`" without saying to create it. The commit at line 203 is typed `docs:` but includes the test from 18.2. Type it `test:`, or split it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The severity conversion for `drop_findings` is not named

The saved `structured_findings[].severity` is lower-case text (`models.py:568`). `verdict_from_severities` takes `Severity` values (Part 1 253-256). The conversion is not assigned. Name where it lives (a Pydantic enum field, or the helper in Part 1 4.1), so `drop_findings` does not derive it again.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two rules have no test

14.2 tests a marked thread, but no case covers a marked thread by another author, which D13 names ("any author," design 421-423). D15's exclusion of already-posted findings from the hidden list (design 498-499) also has no test. Both hold by construction, but a fixture each would pin them.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 22931 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 93
- Tokens — prompt / cached / cache write / completion / reasoning: 4226970 / 3854001 / 372897 / 254046 / not computed
- Duration: 1011.0 s
- Cost: $0.93
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
