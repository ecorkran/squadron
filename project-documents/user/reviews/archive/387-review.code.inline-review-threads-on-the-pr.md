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
reviewedSha: c0a2bf07bb878f1dc54184c482f2bf90ff7fe8fb
reviewedBlob: 4a5bf24dc3c0cfa05091c3ab6e370b14f18528e5
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "tests/cli/test_review_pr.py"
  - "tests/cli/test_review_pr_from.py"
  - "pyproject.toml"
  - "src/squadron/codehost/models.py"
searches:
  - "list_files **/ruff.toml in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*(from click|import click) in /Users/manta/source/repos/manta/squadron"
  - "grep class ReviewDiscussion|class ResolvedPullRequest|class PullRequestState in /Users/manta/source/repos/manta/squadron/src"
  - "grep def cli_runner|-> CliRunner|-> Result in /Users/manta/source/repos/manta/squadron/tests"
  - "grep click\\.testing|from click|import click in /Users/manta/source/repos/manta/squadron/tests"
turns: 13
promptTokens: 138695
cachedTokens: 119340
cacheWriteTokens: 19345
completionTokens: 9677
durationSeconds: 42.4
costUsd: 0.010452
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
    summary: "List passed as the argv of `ProcessTimedOutError`, where other argv values are tuples"
    location: "tests/cli/test_review_pr_inline_failures.py#_REVIEW_FAILURES"
  - id: F003
    severity: concern
    category: consistency-rot
    summary: "Import line in test_review_pr.py exceeds the 88-character limit"
    location: "tests/cli/test_review_pr.py:23"
  - id: F004
    severity: note
    category: dependency-config-debt
    summary: "`click` is imported directly but is not a declared dependency"
    location: "pyproject.toml:21-44"
---

# Review: code — slice 387

**Verdict:** CONCERNS
**Model:** haiku-line-pass
**Earlier findings:** carried 2, new 2, closed 2

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 1 findings | $0.0087 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0018 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | dependency-config-debt | CONCERN | tests/cli/test_review_pr_from.py:10 | click is imported directly but may not be a declared test dependency |

## Earlier findings

Round diff: 777e3f9b9d49163b119db8eb174aa5746de8e4a1..c0a2bf07bb878f1dc54184c482f2bf90ff7fe8fb.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/squadron/cli/commands/review_pr_inline.py:62 | Summary length is unchecked when no unthreaded concern is listed | open | judge | — |
| F002 | CONCERN | tests/cli/test_review_pr_from.py:210 | Test helpers are untyped or typed `object` | closed | judge | — |
| F003 | CONCERN | tests/cli/test_review_pr.py\#_discussion | `_discussion` helper is annotated `-> object` but builds a `ReviewDiscussion` | closed | judge | — |
| F004 | CONCERN | tests/cli/test_review_pr_inline_failures.py\#_REVIEW_FAILURES | List passed as the argv of `ProcessTimedOutError`, where other argv values are tuples | open | judge | — |

## Findings

### [CONCERN] Summary length is unchecked when no unthreaded concern is listed
carried-from: 0

`_summary_body` enforces the 65,536-character limit only through `unthreaded_block`. That function returns `None` before any length check when no entry is listed (`src/squadron/review/pr_unthreaded.py:82-84`). The summary is then built from `[visible, marker]` at `review_pr_inline.py:67` with no length check. If the visible text is over the limit and every concern sits on an added line, the summary write goes out and the host rejects it. The operator gets the host's generic error, not the budget message, and no review is posted.

The budget path has a second defect. When the visible text alone is over the limit and a block is needed, `budget` goes negative, and `UnthreadedBudgetError` then reports "only -N characters are left".

No test covers this. The one budget test (`tests/cli/test_review_pr_inline.py:120`) patches the limit to 300 with an outside-diff finding, so it always takes the block path. Check `visible + marker + joins` against `HOST_COMMENT_MAX_CHARS` in `_summary_body` before calling `unthreaded_block`, and add a test with long summaries and no listed entries.

Reviewer: haiku-xhigh

### [CONCERN] List passed as the argv of `ProcessTimedOutError`, where other argv values are tuples
carried-from: 0

`REVIEW_POST` is a list (`["gh", "api", "-X", "POST"]`) and is passed as the first argument of `ProcessTimedOutError`. Elsewhere in this diff, argv values are tuples: `ProcessResult(argv=())` in `pr_post_support.py`, and `ProcessTimedOutError(("gh", "api"), 30.0)` in `tests/codehost/test_github_reviews.py`. If the exception's parameter is typed as a tuple, strict pyright will flag this entry. I could not open `squadron/core/process_runner.py` to confirm the parameter type. If it is a tuple, pass `tuple(REVIEW_POST)` or make `REVIEW_POST` a tuple.

Reviewer: haiku

### [CONCERN] Import line in test_review_pr.py exceeds the 88-character limit

The new import `from squadron.codehost.models import PullRequestState, ResolvedPullRequest, ReviewDiscussion` is about 92 characters. The Python rules set an 88-character line length and select `E`, which includes E501, so `ruff check` in pre-commit or CI will likely fail. Wrap it in parentheses, one name per line, as `ruff format` would.

Reviewer: haiku

### [NOTE] `click` is imported directly but is not a declared dependency

The new import at `tests/cli/test_review_pr_from.py:9` is one of many direct `click` imports. `click` appears in `src/squadron/cli/commands/review_pr_from.py:13`, `param_parsing.py:7` and `review_revise.py:17`, and in about 40 test files. `pyproject.toml` declares only `typer`, which pulls `click` in transitively. The project's Python rules say to pin direct dependencies, so `click` should be declared, or these imports should go through `typer`. This is pre-existing and project-wide, so it does not need action in this slice.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 1733 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 13
- Tokens — prompt / cached / cache write / completion / reasoning: 138695 / 119340 / 19345 / 9677 / not computed
- Duration: 42.4 s
- Cost: $0.01
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
