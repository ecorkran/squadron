---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 454
  url: https://github.com/ecorkran/squadron/pull/454
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/454
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 24b4a1389a7b287d6703a63f7cca225ba6440c1a
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f/src/squadron/events/builtin/dispatch_artifact.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f/src/squadron/documents/frontmatter.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f/src/squadron/pipeline/actions/dispatch.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f/src/squadron/pipeline/implement_progress.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f/tests/pipeline/actions/test_dispatch_artifact_reprompt.py"
searches:
  - "grep artifact_reprompt|_reprompt_missing|MAX_ARTIFACT_REPROMPTS|_wrote_since|send_follow_up in ."
  - "grep def dispatch_artifact_paths in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f/src/squadron/events/builtin/artifact_paths.py"
  - "grep line-length|\\[tool.ruff|\\[tool.pyright in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f"
  - "grep UnicodeDecodeError|frontmatter in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f/CHANGELOG.md"
  - "grep def expected_artifact_paths in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f/src"
  - "grep dispatch_artifact_paths|expected_artifact_paths|read_frontmatter\\(|stamp.*frontmatter|update_frontmatter\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f/src"
  - "grep def artifact_paths in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-454-b126190f/src"
turns: 13
promptTokens: 247621
cachedTokens: 189197
cacheWriteTokens: 58414
completionTokens: 8047
durationSeconds: 53.6
costUsd: 0.333893
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A second task file with broken frontmatter can still pass after the follow-up"
    location: "src/squadron/events/builtin/dispatch_artifact.py:213-216"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "An impossible date raises instead of being reported as a frontmatter problem"
    location: "src/squadron/documents/frontmatter.py:106-112"
  - id: F003
    severity: note
    category: architectural-decay
    summary: "Two separate parse paths must stay in agreement"
    location: "src/squadron/documents/frontmatter.py:96-115"
  - id: F004
    severity: note
    category: test-debt
    summary: "Some new tests check only the dispatch count"
    location: "tests/pipeline/actions/test_dispatch_artifact_reprompt.py:218-240"
  - id: F005
    severity: pass
    category: correctness
    summary: "Follow-ups are bounded and line numbers are the document's"
    location: "src/squadron/pipeline/actions/dispatch.py:921-944"
---

# Review: code — PR #454

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $0.3339 |

## Findings

### [CONCERN] A second task file with broken frontmatter can still pass after the follow-up

`_frontmatter_reprompt` checks every file written by this dispatch. The post-condition that judges the result does not: `_check_dispatch_artifact_written` (`dispatch_artifact.py:122-131`) returns on the first path with `mtime >= run_started_at`.

A tasks step can have several files, because `artifact_paths` returns one per entry in `task_files`. Suppose part 1 is valid and part 2 is broken:

1. The session is sent the error for part 2.
2. The follow-up leaves part 2 broken.
3. `sent.count(...)` stops further follow-ups.
4. The post-condition checks only part 1 and passes.
5. The broken part 2 goes on to commit and review.

The same happens when an earlier round wrote part 1 and this dispatch wrote a broken part 2.

The first-file-only check predates this PR. The PR now detects the broken file and then lets it through, which contradicts "the run fails as before". Make the post-condition check the frontmatter of every file written since `run_started_at`, and add a two-file test.

Reviewer: sonnet-high

### [CONCERN] An impossible date raises instead of being reported as a frontmatter problem

PyYAML raises a plain `ValueError`, not `yaml.YAMLError`, for an unquoted timestamp-shaped value such as `date: 2026-02-30`. `frontmatter_problem` catches only `YAMLError`, so the exception escapes.

- **Follow-up:** `artifact_reprompt` catches it as `ValueError` (`dispatch_artifact.py:252`) and logs "follow-up skipped". The agent is never asked to fix the value. Problems already collected for other files are dropped too.
- **Post-condition:** `_frontmatter_failure` catches only `OSError` and `UnicodeDecodeError` (`dispatch_artifact.py:75`), so the same `ValueError` propagates out of the event action. No `artifact_invalid` result with a file name is produced.

The old `read_frontmatter` path also let this through. The new function's job is to say why a block can't be read, so catch `ValueError` next to `YAMLError` there, return it as the problem, and add a parametrized case. `parse_frontmatter` (`frontmatter.py:87-90`) has the same gap.

Reviewer: sonnet-high

### [NOTE] Two separate parse paths must stay in agreement

`frontmatter_problem` is documented as explaining why `parse_frontmatter` finds nothing. It repeats the split, load and mapping checks itself. A change to one, such as the `ValueError` handling above, has to be made in both. A shared private helper returning either the mapping or the problem would keep them consistent.

Reviewer: sonnet-high

### [NOTE] Some new tests check only the dispatch count

- `test_a_missing_artifact_then_written_with_bad_frontmatter_gets_both_follow_ups` asserts `await_count == 3`. It would still pass if the two follow-ups were wrong or in the wrong order. Assert the content of each prompt.
- There is no test for a loop round (`iteration > 0`) with broken frontmatter. The new code now sends that back, although a missing artifact in a loop round is left alone.

Reviewer: sonnet-high

### [PASS] Follow-ups are bounded and line numbers are the document's

- There are only two defect kinds and each is sent at most once, so the `while` loop ends after at most two follow-ups.
- The warning names the defect, so each follow-up shows in the logs.
- In `frontmatter_problem`, padding with the leading newlines gives document line numbers for invalid YAML, and the tests cover it with and without leading blank lines.

Reviewer: sonnet-high

### Run Digest

- Response length: 3796 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 247621 / 189197 / 58414 / 8047 / not computed
- Duration: 53.6 s
- Cost: $0.33
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
