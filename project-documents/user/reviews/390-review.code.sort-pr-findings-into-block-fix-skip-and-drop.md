---
docType: review
layer: project
reviewType: code
slice: sort-pr-findings-into-block-fix-skip-and-drop
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: f833cd3ce962ed5ac7a4e311561f5e420538543f
reviewedBlob: a284d851a867a27e99071216f5c8e97adc69e163
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/review/pr_unthreaded.py"
  - "src/squadron/review/pr_threads.py"
  - "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md"
  - "docs/PR-MARKERS.md"
  - "docs/COMMANDS.md"
  - "src/squadron/cli/commands/review_pr_inline.py"
  - "src/squadron/review/pr_comment.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/data/templates/sort-findings.yaml"
  - "src/squadron/core/process_runner.py"
  - "src/squadron/review/postable_review.py"
  - "src/squadron/review/pr_thread_placement.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py"
  - "commands/sq/review.md"
  - "src/squadron/review/review_client.py"
searches:
  - "grep pr_judge_model|CombVerdict|dropped_ids|\\.decisions\\b|summary_only|SummaryOnlyReason|squadron-unthreaded|_fence_for in /Users/manta/source/repos/manta/squadron"
  - "grep summary_only|SummaryOnlyReason|already_posted|\\.sort\\b|review\\.verdict|squadron-unthreaded|_fence_for in /Users/manta/source/repos/manta/squadron/src"
  - "grep already-posted|squadron-unthreaded|blocks merge|does not block|Skipped|skipped|judge-model|pr_judge_model in /Users/manta/source/repos/manta/squadron/docs"
  - "list_files src/squadron/data/templates/sort-findings.yaml in ."
  - "list_files project-documents/user/**/390* in ."
  - "grep def get_typed_config|def get_config|def load_config|def _read_toml|def unset_config|Unknown config key in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _inject_file_contents in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep judge|--drop in /Users/manta/source/repos/manta/squadron/commands"
  - "grep --judge in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep include_bodies\\s*=|def _has_reader|has_reader in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep \"git\",\\s*\"diff\"|\\[\"diff\"|--no-ext-diff|--no-color|TEXT_DECODING\\s*[:=] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def describe_cut_files in /Users/manta/source/repos/manta/squadron/src/squadron/review/diff_files.py"
  - "grep def should_inject_file_bodies in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _SKIP_KEYS.*=|FILE_INPUT_KEYS.*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _run_git_diff\\(ref|def _run_git_diff in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep _PLAIN_PATHS\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/review/rounds/changed_lines.py"
  - "grep def judged_findings in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/pr_judge.py"
  - "grep def effective_tools|def resolve_tools|def tool_suppression in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files .python-version in ."
  - "grep requires-python|pythonVersion|target-version in /Users/manta/source/repos/manta/squadron/pyproject.toml"
turns: 39
promptTokens: 1429509
cachedTokens: 1213265
cacheWriteTokens: 216228
completionTokens: 20761
durationSeconds: 139.7
costUsd: 1.202725
runId: run-20261227-p6-1ead639e
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The judge's `git diff` depends on the operator's git configuration"
    location: "src/squadron/cli/commands/review_pr_judge.py:160"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "`already-posted` can name a finding that has no thread of its own"
    location: "docs/PR-MARKERS.md:88-89"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "Help text and names still say \"post\" for a path that can now only sort"
    location: "src/squadron/cli/commands/review_pr.py:341-344"
  - id: F004
    severity: pass
    category: correctness
    summary: "Verdict and posting behaviour agree across both paths"
    location: "src/squadron/review/saved_pr_review.py:163-182"
  - id: F005
    severity: pass
    category: error-handling-observability
    summary: "A judge that cannot run or answer fails explicitly"
    location: "src/squadron/cli/commands/review_pr_judge.py:158-180"
---

# Review: code — slice 390

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $1.2027 |

## Findings

### [CONCERN] The judge's `git diff` depends on the operator's git configuration

`_change` runs a bare `git diff <range>`, so local git settings change what the judge is sent:

- **`diff.external`:** the judge gets the external tool's output instead of a unified diff. If the tool prints nothing, the run fails with "git diff is empty".
- **`color.ui` or `color.diff` set to `always`:** ANSI codes precede the `diff --git ` headers. `size_diff` then treats the whole diff as one file and cuts it at the per-file limit.
- **Textconv filters and prefix settings:** these also change the text or the file labels.

The verdict now rests on this input, and only a plain unified diff was measured.

`review/rounds/changed_lines.py:24-31` already pins the format for this reason, with `_FORMAT_FLAGS` and `core.quotepath=false`. Use `--no-ext-diff --no-color --no-textconv --src-prefix=a/ --dst-prefix=b/` here too. Place the flags after `diff`, or update the scripted `["git", "diff"]` prefix in `tests/cli/pr_judge_support.py` and the `argv[:2]` assertion in `tests/cli/test_review_pr_judge_run.py`.

The review's own `_run_git_diff` (`src/squadron/review/review_client.py:783`) has the same gap, but this change did not introduce it.

Reviewer: sonnet-high

### [NOTE] `already-posted` can name a finding that has no thread of its own

The document says an `already-posted` entry means "the finding has a thread from an earlier post". `_matching_threads` (`src/squadron/review/pr_threads.py:139-155`) also matches any non-outdated thread on the same path within `CHANGED_LINES_MARGIN` lines, whatever its id.

So a new Block next to an unrelated earlier thread is listed by `_by_answer` (`src/squadron/review/pr_unthreaded.py:103-107`) with an `id` that no thread carries. A Fix matched the same way gets neither a thread nor a list entry, although lines 83-84 say Fixes that got no thread are listed.

The Block still shows in the list and the visible summary. A tool that looks the thread up by `id` will not find it, so the document should mention the nearby-line match.

Reviewer: sonnet-high

### [NOTE] Help text and names still say "post" for a path that can now only sort

`--from FILE --drop IDS --judge` works without `--post`, but `--drop` is still described as leaving ids "out of the post". The same wording is at:

- `docs/COMMANDS.md:168`
- `commands/sq/review.md:291`
- `commands/agents/sq-review/SKILL.md:305`

`post_saved_review` (`src/squadron/cli/commands/review_pr_from.py:78`) now only posts when `post` is set, so its name also no longer matches what it does.

Reviewer: sonnet-high

### [PASS] Verdict and posting behaviour agree across both paths

`apply_sort` sets `FAIL` only for a Block among sent findings and keeps the unsent findings' own severity. An incomplete review never becomes `PASS`.

`review_pr.py:619-641` applies the sorted verdict before the optional post, so the exit code, record and posted marker use the same value. `review_pr_from.py:136` gates only `post_review` on `post`.

Reviewer: sonnet-high

### [PASS] A judge that cannot run or answer fails explicitly

A failed, timed-out or empty diff is logged at WARNING and raised as `JudgeError`, as is a non-integer size limit. Both command paths turn that into exit 1 before any post. The new tests cover each diff failure and assert that no model call or host write follows.

Reviewer: sonnet-high

### Run Digest

- Response length: 3682 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 39
- Tokens — prompt / cached / cache write / completion / reasoning: 1429509 / 1213265 / 216228 / 20761 / not computed
- Duration: 139.7 s
- Cost: $1.20
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
