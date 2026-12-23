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
reviewedSha: ecf172be08207233b76ec5d24ef7c0f18a56493a
reviewedBlob: 4a5bf24dc3c0cfa05091c3ab6e370b14f18528e5
reviewedBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/squadron/cli/commands/review_pr_inline.py"
  - "tests/cli/test_review_pr_inline.py"
  - "tests/cli/test_review_pr_inline_failures.py"
  - "src/squadron/review/pr_unthreaded.py"
  - "src/squadron/review/pr_comment.py"
  - "src/squadron/core/process_runner.py"
  - "tests/cli/pr_inline_support.py"
  - "tests/cli/pr_post_support.py"
  - "src/squadron/review/pr_markers.py"
  - "src/squadron/review/postable_review.py"
searches:
  - "grep HOST_COMMENT_MAX_CHARS|HOST_COMMAND_TIMEOUT_SECONDS|REVIEW_POST\\b|class ProcessTimedOutError|def unthreaded_block|class UnthreadedBudgetError in /Users/manta/source/repos/manta/squadron"
  - "grep HOST_COMMENT_MAX_CHARS|HOST_COMMAND_TIMEOUT_SECONDS|class ProcessTimedOutError|def unthreaded_block|class UnthreadedBudgetError|REVIEWED_MARKER_PREFIX =|def reviewed_marker in /Users/manta/source/repos/manta/squadron/src"
  - "grep ProcessTimedOutError|def write_calls|def fail\\b|def ok\\b|def arm\\b|def runner_of|def summary_calls|def review_calls|def summary_write|def posted_summary in /Users/manta/source/repos/manta/squadron/tests"
  - "grep line-length|line_length|E501|extend-select|ignore in /Users/manta/source/repos/manta/squadron"
  - "grep def set_result|def cli_runner|def patched_host|def pr_review_repo in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def key|class Verdict|CONCERNS = |class StructuredFinding|def structured_findings|class ReviewFinding|    id: str|summary: str|level|def finding_id_of|_id\\b.*=|f\"F\\{|F\\{ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep summary_body|build_inline_plan|_summary_body in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_inline.py"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_inline.py"
  - "grep def _write_summary|body=|summary_body|def _post_summary|create_comment|update_comment in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_post.py"
turns: 22
promptTokens: 448931
cachedTokens: 388264
cacheWriteTokens: 60649
completionTokens: 27741
durationSeconds: 116.8
costUsd: 0.030512
runId: run-20261223-p6-d1918916
squadronVersion: 0.25.20
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "Import line in test_review_pr.py exceeds the 88-character limit"
    location: "tests/cli/test_review_pr.py:23"
  - id: F002
    severity: concern
    category: consistency-rot
    summary: "New guard comment line exceeds the 88-character limit"
    location: "src/squadron/cli/commands/review_pr_inline.py:68"
  - id: F003
    severity: concern
    category: consistency-rot
    summary: "New assertion line in the test exceeds the 88-character limit"
    location: "tests/cli/test_review_pr_inline.py#test_summary_over_the_host_limit_with_no_hidden_list_refuses_with_no_write"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "New refusal test repeats its neighbour's setup"
    location: "tests/cli/test_review_pr_inline.py:129-144"
---

# Review: code — slice 387

**Verdict:** CONCERNS
**Model:** haiku-line-pass
**Earlier findings:** carried 1, new 3, closed 2

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 1 findings | $0.0283 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0022 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

## Earlier findings

Round diff: c0a2bf07bb878f1dc54184c482f2bf90ff7fe8fb..ecf172be08207233b76ec5d24ef7c0f18a56493a.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/squadron/cli/commands/review_pr_inline.py:62 | Summary length is unchecked when no unthreaded concern is listed | closed | judge | — |
| F002 | CONCERN | tests/cli/test_review_pr_inline_failures.py\#_REVIEW_FAILURES | List passed as the argv of `ProcessTimedOutError`, where other argv values are tuples | closed | judge | — |
| F003 | CONCERN | tests/cli/test_review_pr.py:23 | Import line in test_review_pr.py exceeds the 88-character limit | open | judge | — |

## Findings

### [CONCERN] Import line in test_review_pr.py exceeds the 88-character limit
carried-from: 1

The new import `from squadron.codehost.models import PullRequestState, ResolvedPullRequest, ReviewDiscussion` is about 92 characters. The Python rules set an 88-character line length and select `E`, which includes E501, so `ruff check` in pre-commit or CI will likely fail. Wrap it in parentheses, one name per line, as `ruff format` would.

Reviewer: haiku

### [CONCERN] New guard comment line exceeds the 88-character limit

The added line `if len(body) > HOST_COMMENT_MAX_CHARS:  # the block's budget check does not run without one` is roughly 94 characters. The project's required ruff config selects `E`, so E501 will fail the lint step in pre-commit and CI. Move the comment onto its own line above the `if`.

Reviewer: haiku

### [CONCERN] New assertion line in the test exceeds the 88-character limit

The added line `assert any("host takes" in r.getMessage() for r in caplog.records if r.levelno >= logging.WARNING)` is about 110 characters and will trip E501 under the required ruff config. Split it across lines, for example by assigning the filtered records to a variable first. The same long-line pattern appears in the existing test just above it, but that line is not in this diff.

Reviewer: haiku

### [NOTE] New refusal test repeats its neighbour's setup

`test_summary_over_the_host_limit_with_no_hidden_list_refuses_with_no_write` repeats nearly all of `test_visible_text_too_long_for_the_empty_block_refuses_with_no_write` (lines 111-126): the same `HOST_COMMENT_MAX_CHARS` patch to 300, the same `caplog` setup, and the same exit-1, no-write and warning assertions. Only the finding and the expected log substring differ. A `pytest.mark.parametrize` over those two inputs would keep one body. This is a style point; both tests read clearly as written.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 1859 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 22
- Tokens — prompt / cached / cache write / completion / reasoning: 448931 / 388264 / 60649 / 27741 / not computed
- Duration: 116.8 s
- Cost: $0.03
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
