---
docType: review
layer: project
reviewType: code
slice: judge-pr-findings-before-posting
projectRules: [general.md, python.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261223
dateUpdated: 20261223
reviewedSha: 0c43227395cd59a5956b519bedaaaafda9a074c9
reviewedBlob: f00bb7ad8da058bc01bb4d0d9950ebca973b58aa
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/review/postable_review.py"
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "src/squadron/review/saved_pr_review.py"
  - "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/recipes/recipe_outcome.py"
searches:
  - "grep \\.complete\\b|complete=|complete:|is_complete|\\bcomplete\\b.*PASS|PASS.*\\bcomplete\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep 389 D5|D5 in /Users/manta/source/repos/manta/squadron/project-documents"
  - "list_files project-documents/user/**/389-* in /Users/manta/source/repos/manta/squadron"
  - "grep D5|never (shown as |posted as )?PASS|never PASS in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md"
  - "grep never.*PASS|PASS.*never|complete in /Users/manta/source/repos/manta/squadron/project-documents/user/reviews/389-review.code.judge-pr-findings-before-posting.md"
  - "grep apply_judgement|run_judge|review\\.verdict|\\.verdict\\b|complete in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep line-length|E501|\\[tool\\.ruff|extend-select|ignore in /Users/manta/source/repos/manta/squadron"
  - "grep .{89,} in /Users/manta/source/repos/manta/squadron/src/squadron/review/postable_review.py"
turns: 19
promptTokens: 350015
cachedTokens: 310283
cacheWriteTokens: 39712
completionTokens: 13174
durationSeconds: 57.4
costUsd: 0.018097
runId: run-20261223-p6-b759cb78
squadronVersion: 0.26.1
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`e16.py` pairs a judged finding with the wrong `matched_candidate` when the title is reworded"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e16.py"
  - id: F002
    severity: concern
    category: correctness
    summary: "`e16.py` counts `reworded` from the wrong comparison"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e16.py"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "`judge_pr.py` does not catch errors per case, so a failure can leave a partial `.part` file behind"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py#judge_one"
  - id: F004
    severity: concern
    category: correctness
    summary: "`review_pr.py` runs the judge's `_judge` before checking for `--post` in the non-judge path, and `verdict` is taken from the wrong result when judging"
    location: "src/squadron/cli/commands/review_pr.py:530"
  - id: F005
    severity: concern
    category: consistency-rot
    summary: "`review_pr_judge.py` builds an `ExitStack` around a single context manager"
    location: "src/squadron/cli/commands/review_pr_judge.py#run_judge"
  - id: F006
    severity: concern
    category: consistency-rot
    summary: "`refusal.py` changes the `refuse` output by adding `soft_wrap=True` and `escape` is applied only to the message"
    location: "src/squadron/cli/commands/refusal.py:17"
  - id: F007
    severity: note
    category: documentation-drift
    summary: "Docstring scopes the never-PASS rule to judged posts; the unjudged gap is not named"
    location: "src/squadron/review/postable_review.py:27-28"
  - id: F008
    severity: note
    category: documentation-drift
    summary: "Guarantee narrowed from all posts to judged posts"
    location: "src/squadron/review/postable_review.py:27"
---

# Review: code — slice 389

**Verdict:** CONCERNS
**Model:** haiku-line-pass
**Earlier findings:** carried 6, new 2, closed 0

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 1 findings | $0.0167 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0014 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | other | CONCERN | src/squadron/review/postable_review.py:27 | Docstring line exceeds the 88-character limit |

## Earlier findings

Round diff: ec3433408a5f923a576fb9c636ac807c3aafc0f5..0c43227395cd59a5956b519bedaaaafda9a074c9.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | project-documents/user/reference/review-recall-results/20261122-martian/e16.py | `e16.py` pairs a judged finding with the wrong `matched_candidate` when the title is reworded | open | judge | — |
| F002 | CONCERN | project-documents/user/reference/review-recall-results/20261122-martian/e16.py | `e16.py` counts `reworded` from the wrong comparison | open | judge | — |
| F003 | CONCERN | project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py\#judge_one | `judge_pr.py` does not catch errors per case, so a failure can leave a partial `.part` file behind | open | judge | — |
| F004 | CONCERN | src/squadron/cli/commands/review_pr.py:530 | `review_pr.py` runs the judge's `_judge` before checking for `--post` in the non-judge path, and `verdict` is taken from the wrong result when judging | open | judge | — |
| F005 | CONCERN | src/squadron/cli/commands/review_pr_judge.py\#run_judge | `review_pr_judge.py` builds an `ExitStack` around a single context manager | open | judge | — |
| F006 | CONCERN | src/squadron/cli/commands/refusal.py:17 | `refusal.py` changes the `refuse` output by adding `soft_wrap=True` and `escape` is applied only to the message | open | judge | — |

## Findings

### [CONCERN] `e16.py` pairs a judged finding with the wrong `matched_candidate` when the title is reworded
carried-from: 0

`index = max(posted, key=lambda i: ratio(posted[i], matched))` picks the closest title among all posted findings, with no threshold. The result is then used for `reasons` lookups and for `state`. Any golden comment whose candidate has no close match is still attributed to whichever finding scores highest, and it is reported as "dropped" if that finding happens to be dropped. The `CHECK_BELOW` list only prints these matches, it does not exclude them from `lines`. The harness output could therefore list an unrelated dropped finding as a lost golden match.

Reviewer: haiku

### [CONCERN] `e16.py` counts `reworded` from the wrong comparison
carried-from: 0

`reworded += score < 1` counts every golden match whose best score is below 1.0. That includes matches that are unrelated, not just reworded titles. The printed "titles were reworded" count is therefore an overcount, and the label misreports what it measures.

Reviewer: haiku

### [CONCERN] `judge_pr.py` does not catch errors per case, so a failure can leave a partial `.part` file behind
carried-from: 0

`judge_one` writes `target.with_name(target.name + ".part")` and then calls `os.replace`. If `write_text` fails after creating the `.part` file, that file stays on disk. Nothing removes it, and the next run skips the case only when the final file exists, so a stale `.part` is never read. This is minor, but it is a leftover on a failure path. The `gather(..., return_exceptions=True)` collection is correct.

Reviewer: haiku

### [CONCERN] `review_pr.py` runs the judge's `_judge` before checking for `--post` in the non-judge path, and `verdict` is taken from the wrong result when judging
carried-from: 0

`verdict = result.verdict` is assigned before the `if post:` block. When `--judge` changes the verdict, the new value is assigned inside the block only. This is correct only if `judgement` is set exactly when `post` is set. `check_judge_options` enforces `--judge` requires `--post`, so the code is consistent, but the invariant lives in another module and nothing here asserts it. If the two checks drift apart, the exit verdict silently falls back to the unjudged result.

Reviewer: haiku

### [CONCERN] `review_pr_judge.py` builds an `ExitStack` around a single context manager
carried-from: 0

`run_judge` wraps `scratch` in an `ExitStack` only to call `enter_context` once. The comment explains that the `try` covers entry only. A plain `with scratch as entered:` containing the `try` would be simpler and does the same thing. The extra abstraction is unneeded complexity under the project's "resist adding complexity" rule.

Reviewer: haiku

### [CONCERN] `refusal.py` changes the `refuse` output by adding `soft_wrap=True` and `escape` is applied only to the message
carried-from: 0

The `refuse` helper now sets `soft_wrap=True`, which the previous `_refuse` did not. This changes how long refusal messages print for every existing caller, including `--from` refusals. The change is not explained in the diff and no test in the shown diff covers it.

Reviewer: haiku

### [NOTE] Docstring scopes the never-PASS rule to judged posts; the unjudged gap is not named

The new wording is accurate. `apply_judgement` sets the verdict to UNKNOWN or FAIL when `review.complete is False` (`src/squadron/cli/commands/review_pr_judge.py:149-152`). Both judged paths post that verdict: the new-review path reads `review.verdict` after `apply_judgement` (`src/squadron/cli/commands/review_pr.py:546-552`), and the `--from` path calls `apply_judgement` before `post_review` (`src/squadron/cli/commands/review_pr_from.py:131-142`). The summary and the reviewed marker both read `review.verdict` (`src/squadron/review/pr_comment.py:62`, `src/squadron/cli/commands/review_pr_inline.py:67`).

The rule does not hold for an unjudged post. `drop_findings` recomputes the verdict with most-severe-wins and never checks `complete` (`src/squadron/review/saved_pr_review.py:142-160`). So `--from --drop` without `--judge` can post PASS for an incomplete review. The 389 design says so in D5 ("the same gap there is issue #424"). The class docstring now implies the rule is scoped to judged posts, but it does not say the unjudged path breaks it. A reader of the class would not learn the gap from it. Citing #424 in the docstring would close that.

Reviewer: haiku-xhigh

### [NOTE] Guarantee narrowed from all posts to judged posts

The original text said a failed-stage recipe review "must never be posted as PASS". The new text says only that a judged post "never shows as PASS". If an unjudged post can also show PASS for a failed-stage review, the docstring no longer describes the contract. I could not read the surrounding code to check this, so the author should confirm the intended scope.

Reviewer: haiku

### Run Digest

- Response length: 2353 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 19
- Tokens — prompt / cached / cache write / completion / reasoning: 350015 / 310283 / 39712 / 13174 / not computed
- Duration: 57.4 s
- Cost: $0.02
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
