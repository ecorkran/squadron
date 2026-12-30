---
docType: review
layer: project
reviewType: code
slice: inline-review-threads-on-the-pr
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261222
dateUpdated: 20261222
reviewedSha: 777e3f9b9d49163b119db8eb174aa5746de8e4a1
reviewedBlob: 4a5bf24dc3c0cfa05091c3ab6e370b14f18528e5
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_pr_inline.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/review/pr_unthreaded.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "src/squadron/codehost/github_cli.py"
  - "pyproject.toml"
  - "src/squadron/review/persistence.py"
  - "src/squadron/codehost/refs.py"
searches:
  - "grep compose_comment|_neutralize_marker|_post_review\\b in /Users/manta/source/repos/manta/squadron"
  - "grep def _classify_failure|def _log_and_raise|def _run_gh|class HostRequestRejectedError|self\\.status|status: int|def __init__ in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep ^.{89,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{89,}$ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep line-length|\\[tool\\.ruff|extend-select|\\[tool\\.pyright\\]|typeCheckingMode in /Users/manta/source/repos/manta/squadron"
  - "list_files docs/PR-MARKERS.md in /Users/manta/source/repos/manta/squadron"
  - "grep ^.{89,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{89,}$ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests/review"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests/codehost"
  - "grep def _classify_http_status|def _classify_graphql_errors|422|HostRequestRejectedError\\( in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_cli.py"
  - "grep def to_discussions|body=|def dig_list|def paths_match|def location_span|def location_path|UNVERIFIED_LOCATION\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep head_sha=|RefMovedSinceResolutionError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RefMovedSinceResolutionError|fetch_and_range\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep D6|within|margin|already on the pull request|same line|nearby in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md"
  - "grep ^\\s+def \\w+\\(|^    def \\w+ in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/protocol.py"
  - "grep def _hermetic_pr_repo|def _discussion|-> object:|result: object|# type: ignore\\[no-untyped-def\\] in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep \"structured_findings\"|class Verdict|UNKNOWN = |\"verdict\": in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep def resolve_head|expected|moved_since_resolution\\( in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/refs.py"
  - "list_files **/site-packages/click/__init__.py in /Users/manta/source/repos/manta/squadron/.venv"
  - "grep def resolve_head in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep ParameterSource in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/click/__init__.py"
  - "list_files tests/load/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep load test|load-test|tests/load|NFR|throughput|latency in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md"
  - "grep ^def |^class |^    def marked_threads|^\\s*\\)$ in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_reviews.py"
  - "grep reviewThreads|list_unresolved_discussions|list_marked_threads|MAX_DISCUSSION_PAGES|review_thread|_review_thread_pages in /Users/manta/source/repos/manta/squadron/tests/load"
  - "grep ^(async )?def test_|^\"\"\"|^# |^#: in /Users/manta/source/repos/manta/squadron/tests/load/test_github_issue_paging.py"
  - "grep HOST_COMMENT_MAX_CHARS|UnthreadedBudgetError|cannot post the summary in /Users/manta/source/repos/manta/squadron/tests"
turns: 43
promptTokens: 2650184
cachedTokens: 2299337
cacheWriteTokens: 350817
completionTokens: 141249
durationSeconds: 563.1
costUsd: 0.832726
runId: run-20261223-p6-d1918916
squadronVersion: 0.25.20
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Summary length is unchecked when no unthreaded concern is listed"
    location: "src/squadron/cli/commands/review_pr_inline.py:62"
  - id: F002
    severity: concern
    category: type-contract-debt
    summary: "Test helpers are untyped or typed `object`"
    location: "tests/cli/test_review_pr_from.py:210"
  - id: F003
    severity: concern
    category: type-contract-debt
    summary: "`_discussion` helper is annotated `-> object` but builds a `ReviewDiscussion`"
    location: "tests/cli/test_review_pr.py#_discussion"
  - id: F004
    severity: concern
    category: type-contract-debt
    summary: "List passed as the argv of `ProcessTimedOutError`, where other argv values are tuples"
    location: "tests/cli/test_review_pr_inline_failures.py#_REVIEW_FAILURES"
  - id: F005
    severity: note
    category: documentation-drift
    summary: "The help text does not mention threads"
    location: "src/squadron/cli/commands/review_pr.py:266"
  - id: F006
    severity: note
    category: consistency-rot
    summary: "Three different matchers for the thread marker"
    location: "src/squadron/codehost/github_reviews.py:65"
---

# Review: code — slice 387

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.5866 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.2451 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0010 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | src/squadron/codehost/github_cli.py:464 | Review-thread paging has no load test |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/cli/commands/review_pr_from.py:43 | The refuse and fail helpers are duplicated |
| haiku-xhigh | architectural-decay | CONCERN | tests/cli/test_review_pr_from.py:44 | The `_hermetic_pr_repo` autouse fixture is copied into seven test modules |

## Findings

### [CONCERN] Summary length is unchecked when no unthreaded concern is listed

`_summary_body` enforces the 65,536-character limit only through `unthreaded_block`. That function returns `None` before any length check when no entry is listed (`src/squadron/review/pr_unthreaded.py:82-84`). The summary is then built from `[visible, marker]` at `review_pr_inline.py:67` with no length check. If the visible text is over the limit and every concern sits on an added line, the summary write goes out and the host rejects it. The operator gets the host's generic error, not the budget message, and no review is posted.

The budget path has a second defect. When the visible text alone is over the limit and a block is needed, `budget` goes negative, and `UnthreadedBudgetError` then reports "only -N characters are left".

No test covers this. The one budget test (`tests/cli/test_review_pr_inline.py:120`) patches the limit to 300 with an outside-diff finding, so it always takes the block path. Check `visible + marker + joins` against `HOST_COMMENT_MAX_CHARS` in `_summary_body` before calling `unthreaded_block`, and add a test with long summaries and no listed entries.

Reviewer: haiku-xhigh

### [CONCERN] Test helpers are untyped or typed `object`

`_assert_refused_before_any_call` takes `result: object` and then needs `# type: ignore[attr-defined]` at each use. Other instances are `tests/cli/test_review_pr_inline_threads.py:75`, where `run_inline` has no return annotation and a blanket ignore; `tests/cli/conftest.py:217`, where `fake_result` has no annotation; and `tests/cli/test_review_pr.py:221`, where `_discussion` returns `object` though it builds a `ReviewDiscussion`. `pyproject.toml` sets pyright's `include` to `src`, so nothing checks these. The project's Python rule still requires typed signatures. Type the helpers with the `CliRunner` result type and `ReviewDiscussion`, and remove the ignores.

Reviewer: haiku-xhigh

### [CONCERN] `_discussion` helper is annotated `-> object` but builds a `ReviewDiscussion`

The helper constructs a `ReviewDiscussion` but declares its return type as `object`. Its callers then pass `list[object]` into `_FakeHost([...])`, which takes discussions. Under the project's strict pyright setting for test code, this is a type error. The `ReviewDiscussion` import inside the function body hides the mismatch. The two new tests that call it, `test_a_squadron_thread_is_left_out_and_a_persons_thread_on_the_line_stays` and `test_only_squadron_threads_leave_no_discussions_heading`, are affected. Fix: annotate the return as `ReviewDiscussion` and move the import to module level.

Reviewer: haiku

### [CONCERN] List passed as the argv of `ProcessTimedOutError`, where other argv values are tuples

`REVIEW_POST` is a list (`["gh", "api", "-X", "POST"]`) and is passed as the first argument of `ProcessTimedOutError`. Elsewhere in this diff, argv values are tuples: `ProcessResult(argv=())` in `pr_post_support.py`, and `ProcessTimedOutError(("gh", "api"), 30.0)` in `tests/codehost/test_github_reviews.py`. If the exception's parameter is typed as a tuple, strict pyright will flag this entry. I could not open `squadron/core/process_runner.py` to confirm the parameter type. If it is a tuple, pass `tuple(REVIEW_POST)` or make `REVIEW_POST` a tuple.

Reviewer: haiku

### [NOTE] The help text does not mention threads

`--post` says it posts the review "as one comment" (`review_pr.py:266-268`). With `--inline` it also opens review threads. `--dry-run` says it prints "the comment that --post would write" (`review_pr.py:277-281`). With `--inline` it also prints one `--- thread:` block per planned thread (`review_pr_inline.print_dry_run`). Reword both to name the threads.

Reviewer: haiku-xhigh

### [NOTE] Three different matchers for the thread marker

Discovery matches the exact prefix `<!-- squadron-finding: <key> ` (`marked_threads`, `github_reviews.py:65-69`, built from `pr_markers.thread_marker_query`). `assemble_pr_metadata` matches `THREAD_MARKER_PREFIX` only (`review_pr.py:73-77`). `parse_thread_marker` is lenient about spacing (`pr_markers._fields`). The project rule prefers lenient matching. Squadron writes one format, so the practical risk is low. But a thread whose marker was reformatted would not be discovered, so D6 would post a duplicate with no log line. Build `marked_threads` on `parse_thread_marker` so there is one matcher.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 5404 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 43
- Tokens — prompt / cached / cache write / completion / reasoning: 2650184 / 2299337 / 350817 / 141249 / not computed
- Duration: 563.1 s
- Cost: $0.83
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
