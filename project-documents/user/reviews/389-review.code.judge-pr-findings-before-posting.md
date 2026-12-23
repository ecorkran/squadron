---
docType: review
layer: project
reviewType: code
slice: judge-pr-findings-before-posting
projectRules: [general.md, python.md, sql.md, testing.md]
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
reviewedSha: 5edd0d45310ae9027db622c8a11d03c93c84964d
reviewedBlob: f00bb7ad8da058bc01bb4d0d9950ebca973b58aa
reviewedBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py"
  - "src/squadron/cli/commands/refusal.py"
  - "tests/cli/test_refusal.py"
  - "src/squadron/core/file_write.py"
  - "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md"
  - "tests/_hermetic.py"
  - "tests/conftest.py"
  - "tests/core/test_file_write.py"
  - "pyproject.toml"
searches:
  - "grep def write_new_file|force in /Users/manta/source/repos/manta/squadron/src/squadron/core/file_write.py"
  - "grep \\bos\\.|import os|\\.part\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep \\.part\\b|\\*\\.part|with_name\\(.*part in /Users/manta/source/repos/manta/squadron"
  - "grep FORCE_COLOR|NO_COLOR|COLUMNS|TERM\\b in /Users/manta/source/repos/manta/squadron"
  - "grep write_new_file|file_write in /Users/manta/source/repos/manta/squadron"
  - "list_files **/test_refusal.py in /Users/manta/source/repos/manta/squadron"
  - "grep \\.part|judge_pr in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep def file\\(self\\)|_file\\b.*stderr|sys\\.stderr if self\\.stderr in /Users/manta/source/repos/manta/squadron"
  - "list_files **/rich/console.py in /Users/manta/source/repos/manta/squadron/.venv/lib"
  - "grep .{0,100}\\.part.{0,60} in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep def file\\(self\\)|sys\\.stderr|self\\._file in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/rich/console.py"
  - "grep RE_TAGS|_escape|re\\.compile in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/rich/markup.py"
  - "grep line-length|\\[tool\\.ruff|extend-exclude|exclude\\s*= in /Users/manta/source/repos/manta/squadron"
turns: 25
promptTokens: 514986
cachedTokens: 434629
cacheWriteTokens: 80335
completionTokens: 27819
durationSeconds: 120.8
costUsd: 0.034967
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
    category: correctness
    summary: "`review_pr.py` runs the judge's `_judge` before checking for `--post` in the non-judge path, and `verdict` is taken from the wrong result when judging"
    location: "src/squadron/cli/commands/review_pr.py:530"
  - id: F004
    severity: concern
    category: consistency-rot
    summary: "`review_pr_judge.py` builds an `ExitStack` around a single context manager"
    location: "src/squadron/cli/commands/review_pr_judge.py#run_judge"
  - id: F005
    severity: note
    category: documentation-drift
    summary: "Task 14.1 still describes the `.part` write that the code no longer does"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py:97"
  - id: F006
    severity: note
    category: correctness
    summary: "Removed `os` import may break other uses in judge_pr.py"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py:12"
  - id: F007
    severity: note
    category: correctness
    summary: "write_new_file import and force=True semantics are unverified"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py:97"
  - id: F008
    severity: note
    category: test-debt
    summary: "Test does not exercise markup escaping"
    location: "tests/cli/test_refusal.py:7"
---

# Review: code — slice 389

**Verdict:** CONCERNS
**Model:** haiku-line-pass
**Earlier findings:** carried 4, new 4, closed 2

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 2 findings | $0.0302 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0048 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/cli/test_refusal.py:8-16 | The "brackets kept" test never reaches the escape path |

## Earlier findings

Round diff: 0c43227395cd59a5956b519bedaaaafda9a074c9..5edd0d45310ae9027db622c8a11d03c93c84964d.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | project-documents/user/reference/review-recall-results/20261122-martian/e16.py | `e16.py` pairs a judged finding with the wrong `matched_candidate` when the title is reworded | open | judge | — |
| F002 | CONCERN | project-documents/user/reference/review-recall-results/20261122-martian/e16.py | `e16.py` counts `reworded` from the wrong comparison | open | judge | — |
| F003 | CONCERN | project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py\#judge_one | `judge_pr.py` does not catch errors per case, so a failure can leave a partial `.part` file behind | closed | judge | — |
| F004 | CONCERN | src/squadron/cli/commands/review_pr.py:530 | `review_pr.py` runs the judge's `_judge` before checking for `--post` in the non-judge path, and `verdict` is taken from the wrong result when judging | open | judge | — |
| F005 | CONCERN | src/squadron/cli/commands/review_pr_judge.py\#run_judge | `review_pr_judge.py` builds an `ExitStack` around a single context manager | open | judge | — |
| F006 | CONCERN | src/squadron/cli/commands/refusal.py:17 | `refusal.py` changes the `refuse` output by adding `soft_wrap=True` and `escape` is applied only to the message | closed | judge | — |

## Findings

### [CONCERN] `e16.py` pairs a judged finding with the wrong `matched_candidate` when the title is reworded
carried-from: 0

`index = max(posted, key=lambda i: ratio(posted[i], matched))` picks the closest title among all posted findings, with no threshold. The result is then used for `reasons` lookups and for `state`. Any golden comment whose candidate has no close match is still attributed to whichever finding scores highest, and it is reported as "dropped" if that finding happens to be dropped. The `CHECK_BELOW` list only prints these matches, it does not exclude them from `lines`. The harness output could therefore list an unrelated dropped finding as a lost golden match.

Reviewer: haiku

### [CONCERN] `e16.py` counts `reworded` from the wrong comparison
carried-from: 0

`reworded += score < 1` counts every golden match whose best score is below 1.0. That includes matches that are unrelated, not just reworded titles. The printed "titles were reworded" count is therefore an overcount, and the label misreports what it measures.

Reviewer: haiku

### [CONCERN] `review_pr.py` runs the judge's `_judge` before checking for `--post` in the non-judge path, and `verdict` is taken from the wrong result when judging
carried-from: 0

`verdict = result.verdict` is assigned before the `if post:` block. When `--judge` changes the verdict, the new value is assigned inside the block only. This is correct only if `judgement` is set exactly when `post` is set. `check_judge_options` enforces `--judge` requires `--post`, so the code is consistent, but the invariant lives in another module and nothing here asserts it. If the two checks drift apart, the exit verdict silently falls back to the unjudged result.

Reviewer: haiku

### [CONCERN] `review_pr_judge.py` builds an `ExitStack` around a single context manager
carried-from: 0

`run_judge` wraps `scratch` in an `ExitStack` only to call `enter_context` once. The comment explains that the `try` covers entry only. A plain `with scratch as entered:` containing the `try` would be simpler and does the same thing. The extra abstraction is unneeded complexity under the project's "resist adding complexity" rule.

Reviewer: haiku

### [NOTE] Task 14.1 still describes the `.part` write that the code no longer does

The change replaces the `.part` plus `os.replace` sequence with `write_new_file(..., force=True)`, which writes a temp sibling and replaces the target. The checked task at `project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:425` still says "Write to a `.part` file and move it". Update that line to name the helper so the record matches the code.

Reviewer: haiku-xhigh

### [NOTE] Removed `os` import may break other uses in judge_pr.py

The diff drops `import os` because the `.part` and `os.replace` lines were replaced by `write_new_file(...)`. This is safe only if nothing else in the file calls `os.*`. I could not confirm that without reading the file. If any remaining `os.` reference exists, the script fails with `NameError` at runtime.

Reviewer: haiku

### [NOTE] write_new_file import and force=True semantics are unverified

The new call `write_new_file(target, json.dumps(output, indent=1).encode(), force=True)` relies on `squadron.core.file_write.write_new_file` existing with that signature. I could not confirm that. The change also drops the explicit `.part` plus `os.replace` atomic write. Whether the replacement is still atomic depends on `write_new_file`'s implementation, which I did not read. Confirm both before relying on this in the recall run.

Reviewer: haiku

### [NOTE] Test does not exercise markup escaping

The new test checks that a long message prints on one line with brackets kept. The `[--judge]` bracket is not a Rich markup tag, so the test does not confirm that `escape()` protects real markup-like text such as `[bold]`. This is a coverage gap, not a defect in the diff.

Reviewer: haiku

### Run Digest

- Response length: 2379 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 25
- Tokens — prompt / cached / cache write / completion / reasoning: 514986 / 434629 / 80335 / 27819 / not computed
- Duration: 120.8 s
- Cost: $0.03
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
